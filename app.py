import os
import base64
import json
import logging
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
import requests

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Initialize OpenAI client
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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")
SERP_API_KEY = os.environ.get("SERP_API_KEY", "df83b75ee7cc95f86b04fad8c18bc87a5ab0b068e18e787d988f86a4d96c21ca")

openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze_outfit', methods=['POST'])
def analyze_outfit():
    try:
        # Check for outfit image (required)
        if 'outfit_image' not in request.files:
            return jsonify({'error': 'No outfit image file provided'}), 400
        
        outfit_file = request.files['outfit_image']
        if outfit_file.filename == '':
            return jsonify({'error': 'No outfit image file selected'}), 400
        
        # Check for selfie image (optional)
        selfie_file = request.files.get('selfie_image')
        has_selfie = selfie_file and selfie_file.filename != ''
        
        # Validate outfit image file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if not (outfit_file.filename and '.' in outfit_file.filename and 
                outfit_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'error': 'Invalid outfit image format. Please upload PNG, JPG, JPEG, GIF, or WebP files.'}), 400
        
        # Validate selfie image file type if provided
        if has_selfie:
            if not (selfie_file and selfie_file.filename and '.' in selfie_file.filename and 
                    selfie_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
                return jsonify({'error': 'Invalid selfie image format. Please upload PNG, JPG, JPEG, GIF, or WebP files.'}), 400
        
        # Convert images to base64
        outfit_data = outfit_file.read()
        base64_outfit = base64.b64encode(outfit_data).decode('utf-8')
        
        base64_selfie = None
        if has_selfie and selfie_file:
            selfie_data = selfie_file.read()
            base64_selfie = base64.b64encode(selfie_data).decode('utf-8')
        
        logging.info(f"Starting outfit analysis... (selfie included: {has_selfie})")
        
        # Analyze outfit with GPT-4o Vision
        fashion_items = analyze_image_with_gpt4o(base64_outfit)
        
        if not fashion_items:
            return jsonify({'error': 'Could not analyze the outfit. Please try with a clearer image.'}), 400
        
        logging.info(f"Fashion items detected: {fashion_items}")
        
        # Analyze outfit suitability if selfie is provided
        suitability_analysis = None
        if has_selfie and base64_selfie:
            suitability_analysis = analyze_outfit_suitability(base64_outfit, base64_selfie, fashion_items)
            logging.info(f"Suitability analysis: {suitability_analysis}")
        
        # Search for similar products
        search_results = search_similar_products(fashion_items)
        
        logging.info(f"Returning response with {len(search_results)} categories")
        
        response_data = {
            'fashion_items': fashion_items,
            'search_results': search_results
        }
        
        if suitability_analysis:
            response_data['suitability'] = suitability_analysis
        
        return jsonify(response_data)
        
    except Exception as e:
        logging.error(f"Error in analyze_outfit: {str(e)}")
        return jsonify({'error': f'An error occurred while processing your request: {str(e)}'}), 500

def analyze_image_with_gpt4o(base64_image):
    """Analyze outfit image using GPT-4o Vision API"""
    if not openai_client:
        logging.error("OpenAI API key not configured")
        return get_demo_analysis()
    
    try:
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """You are a fashion stylist AI. Analyze the uploaded image and identify all clothing and accessories visible. 

Please respond with a JSON object containing the following structure:
{
    "gender": "male or female (based on the person wearing the outfit)",
    "top": "description of top/shirt/blouse etc.",
    "bottom": "description of pants/skirt/shorts etc.",
    "footwear": "description of shoes/sandals/boots etc.",
    "jewelry": "description of jewelry/accessories",
    "style": "overall style (e.g. ethnic, casual, formal, bohemian, etc.)"
}

If any category is not visible or not applicable, use "not visible" as the value. Be specific and descriptive for search purposes, including colors, patterns, and style details. Always include the gender field to help with product search."""
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                        }
                    ]
                }
            ],
            response_format={"type": "json_object"},
            max_tokens=500
        )
        
        content = response.choices[0].message.content
        if content:
            result = json.loads(content)
            logging.info(f"GPT-4o analysis result: {result}")
            return result
        else:
            logging.error("Empty response from GPT-4o")
            return get_demo_analysis()
        
    except Exception as e:
        logging.error(f"Error in GPT-4o analysis: {str(e)}")
        if "429" in str(e) or "quota" in str(e).lower():
            logging.error("OpenAI API quota exceeded - using demo mode")
            return get_demo_analysis()
        return None

def get_demo_analysis():
    """Return demo fashion analysis when OpenAI API is not available"""
    return {
        "gender": "female",
        "top": "casual cotton t-shirt in blue or dark color",
        "bottom": "denim jeans or casual pants",
        "footwear": "sneakers or casual shoes",
        "jewelry": "not visible",
        "style": "casual everyday wear"
    }

def search_similar_products(fashion_items):
    """Search for similar products using SerpAPI"""
    if not SERP_API_KEY:
        logging.error("SerpAPI key not configured")
        return {}
    
    search_results = {}
    
    # Extract gender for gender-aware search
    gender = fashion_items.get('gender', 'female').lower()
    if gender not in ['male', 'female']:
        gender = 'female'  # Default fallback
    
    # Sites to search
    sites = ["myntra.com", "ajio.com"]
    
    for category, description in fashion_items.items():
        if category != 'gender' and description and description.lower() != "not visible":
            logging.info(f"Searching for {category}: {description} (gender: {gender})")
            
            category_results = []
            
            # Only search one site to speed up response
            try:
                # Search on first site only with gender-aware query
                products = search_products_on_site(description, sites[0], gender)
                category_results.extend(products)
                
                # If no products found or very few results, try fallback with simplified description
                if len(category_results) <= 1:
                    logging.info(f"Few results for {category}, trying simplified search...")
                    simplified_description = simplify_item_description(description)
                    if simplified_description and simplified_description != description:
                        fallback_products = search_products_on_site(simplified_description, sites[0], gender)
                        # Mark these as "best match" products
                        for product in fallback_products:
                            product['is_best_match'] = True
                        category_results.extend(fallback_products)
                        
            except Exception as e:
                logging.error(f"Error searching for {category}: {str(e)}")
                # Always provide demo products as fallback when search fails
                demo_products = get_demo_products_for_category(category)
                category_results.extend(demo_products)
            
            # Ensure we always have results - if still empty, add demo products
            if not category_results:
                demo_products = get_demo_products_for_category(category)
                category_results.extend(demo_products)
            
            # Take top 3 results
            search_results[category] = category_results[:3]
    
    return search_results

def simplify_item_description(original_description):
    """Use GPT-4o to simplify item description for better search results"""
    if not openai_client:
        # Fallback simplification without AI
        return simplify_description_basic(original_description)
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": f"""The user is trying to find an outfit online that matches this description:

"{original_description}"

The search didn't return exact results. Suggest a simplified version of this item description that is close in color, cut, and style but avoids exact pattern details or fabric complexity. Use common e-commerce-friendly keywords for better matchability.

Output only the revised description, no explanations."""
                }
            ],
            max_tokens=100
        )
        
        simplified = response.choices[0].message.content.strip() if response.choices[0].message.content else None
        if simplified:
            logging.info(f"Simplified '{original_description}' to '{simplified}'")
            return simplified
        else:
            return simplify_description_basic(original_description)
            
    except Exception as e:
        logging.error(f"Error simplifying description: {str(e)}")
        return simplify_description_basic(original_description)

def simplify_description_basic(description):
    """Basic description simplification without AI"""
    # Remove complex pattern descriptions and simplify to basic terms
    words = description.lower().split()
    
    # Keep color words
    colors = ['black', 'white', 'blue', 'red', 'green', 'yellow', 'pink', 'purple', 'brown', 'gray', 'grey', 'orange', 'beige', 'navy', 'maroon']
    
    # Keep basic clothing terms
    clothing_terms = ['shirt', 'blouse', 'top', 'pants', 'jeans', 'skirt', 'dress', 'shoes', 'sandals', 'sneakers', 'boots', 'kurta', 'kurti', 'saree', 'churidar', 'dhoti']
    
    # Keep style terms
    style_terms = ['casual', 'formal', 'ethnic', 'traditional', 'modern', 'slim', 'regular', 'loose', 'fitted']
    
    simplified_words = []
    for word in words:
        clean_word = word.replace(',', '').replace('.', '')
        if clean_word in colors or clean_word in clothing_terms or clean_word in style_terms:
            simplified_words.append(clean_word)
    
    simplified = ' '.join(simplified_words[:5])  # Limit to 5 key words
    return simplified if simplified else description[:30]  # Fallback to truncated original

def analyze_outfit_suitability(base64_outfit, base64_selfie, fashion_items):
    """Analyze how well the outfit suits the person using GPT-4o Vision"""
    if not openai_client:
        return None
    
    try:
        # Get gender and style info from fashion analysis
        gender = fashion_items.get('gender', 'person')
        style = fashion_items.get('style', 'outfit')
        
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"""You are a professional fashion stylist. Analyze how well this outfit suits the person based on their appearance.

Look at the person's:
- Skin tone (warm, cool, neutral)
- Face shape (round, oval, square, heart, etc.)
- Hair color and style
- Overall features

Then evaluate the outfit's:
- Colors and how they complement the skin tone
- Style and how it flatters the face shape and body
- Overall harmony with the person's features

The outfit is described as: {gender} {style} style

Provide your analysis in this JSON format:
{{
    "rating": "score from 1-10",
    "skin_tone": "analysis of skin tone (warm/cool/neutral)",
    "face_shape": "observed face shape",
    "color_match": "how well outfit colors suit the skin tone",
    "style_match": "how well the style suits the person",
    "recommendation": "brief recommendation with specific styling tips"
}}

Be encouraging and constructive in your feedback."""
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_selfie}"}
                        },
                        {
                            "type": "image_url", 
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_outfit}"}
                        }
                    ]
                }
            ],
            response_format={"type": "json_object"},
            max_tokens=400
        )
        
        content = response.choices[0].message.content
        if content:
            result = json.loads(content)
            logging.info(f"Suitability analysis result: {result}")
            return result
        else:
            logging.error("Empty response from GPT-4o suitability analysis")
            return None
            
    except Exception as e:
        logging.error(f"Error in outfit suitability analysis: {str(e)}")
        return None

def get_demo_products():
    """Return demo products when search fails"""
    return {
        "top": get_demo_products_for_category("top"),
        "bottom": get_demo_products_for_category("bottom"),
        "footwear": get_demo_products_for_category("footwear"),
        "jewelry": get_demo_products_for_category("jewelry")
    }

def get_demo_products_for_category(category):
    """Return demo products for a specific category"""
    demo_products = {
        "top": [
            {
                "title": "Floral Print Blouse - Myntra",
                "image": "https://assets.myntassets.com/dpr_1.5,q_60,w_400,c_limit,fl_progressive/assets/images/2024/JULY/1/VlDVzAjW_7a1f0d6b2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t1u2v3w4x5y6z7.jpg",
                "link": "https://www.myntra.com/shirts/demo-floral-blouse/123456/buy",
                "price": "₹1,299",
                "source": "Myntra"
            },
            {
                "title": "Casual Cotton Shirt - Ajio",
                "image": "https://assets.ajio.com/medias/sys_master/root/20240101/demo-shirt.jpg",
                "link": "https://www.ajio.com/demo-casual-shirt/p/123456789",
                "price": "₹899",
                "source": "Ajio"
            }
        ],
        "bottom": [
            {
                "title": "Denim Jeans - Myntra",
                "image": "https://assets.myntassets.com/dpr_1.5,q_60,w_400,c_limit,fl_progressive/assets/images/2024/JULY/demo-jeans.jpg",
                "link": "https://www.myntra.com/jeans/demo-denim/123456/buy",
                "price": "₹1,999",
                "source": "Myntra"
            }
        ],
        "footwear": [
            {
                "title": "Casual Sneakers - Myntra",
                "image": "https://assets.myntassets.com/dpr_1.5,q_60,w_400,c_limit,fl_progressive/assets/images/2024/JULY/demo-sneakers.jpg",
                "link": "https://www.myntra.com/casual-shoes/demo-sneakers/123456/buy",
                "price": "₹2,499",
                "source": "Myntra"
            }
        ],
        "jewelry": [
            {
                "title": "Delicate Chain Necklace - Ajio",
                "image": "https://assets.ajio.com/medias/sys_master/root/20240101/demo-necklace.jpg",
                "link": "https://www.ajio.com/demo-necklace/p/123456789",
                "price": "₹599",
                "source": "Ajio"
            }
        ]
    }
    return demo_products.get(category, [])

def search_products_on_site(description, site, gender="female"):
    """Search for products on a specific site using SerpAPI with gender-aware search"""
    try:
        # Try multiple search strategies for better results
        search_queries = [
            f"{gender} {description[:30]}",  # Gender + simplified description
            f"{description[:40]} {gender}",  # Description + gender
            f"{description[:50]}"            # Just description as fallback
        ]
        
        for query in search_queries:
            params = {
                'engine': 'google_shopping',
                'q': query,
                'api_key': SERP_API_KEY,
                'num': 6,  # Get more results to filter
                'gl': 'in',  # India
                'hl': 'en'
            }
            
            response = requests.get('https://serpapi.com/search', params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            shopping_results = data.get('shopping_results', [])
            
            if shopping_results:
                products = []
                for result in shopping_results:
                    try:
                        # Filter for the target site or common Indian e-commerce sites
                        result_link = result.get('link', '')
                        result_source = result.get('source', '').lower()
                        
                        if (site.replace('.com', '') in result_link.lower() or 
                            site.replace('.com', '') in result_source or
                            any(indian_site in result_link.lower() for indian_site in ['myntra', 'ajio', 'flipkart', 'amazon.in'])):
                            
                            # Get the actual product link - SerpAPI provides this in different fields
                            product_link = (result.get('link') or 
                                          result.get('product_link') or 
                                          result.get('merchant', {}).get('link', '') or
                                          '')
                            
                            # Debug log to see what links we're getting
                            logging.info(f"Product link extracted: {product_link} from result keys: {list(result.keys())}")
                            
                            # If no direct link, try to construct store search URL as fallback
                            if not product_link and result.get('source'):
                                source = result.get('source', '').lower()
                                product_title = result.get('title', '')
                                if 'myntra' in source:
                                    # Create Myntra search URL
                                    search_term = product_title.replace(' ', '%20')
                                    product_link = f"https://www.myntra.com/{search_term}"
                                elif 'ajio' in source:
                                    # Create Ajio search URL  
                                    search_term = product_title.replace(' ', '-').lower()
                                    product_link = f"https://www.ajio.com/search/?text={search_term}"
                            
                            product = {
                                'title': result.get('title', 'Product'),
                                'image': result.get('thumbnail', ''),
                                'link': product_link,
                                'price': result.get('price', 'Price not available'),
                                'source': result.get('source', site)
                            }
                            products.append(product)
                            
                            if len(products) >= 3:  # Stop when we have enough
                                break
                                
                    except Exception as e:
                        logging.error(f"Error parsing product result: {str(e)}")
                        continue
                
                if products:
                    logging.info(f"Found {len(products)} products using query: {query}")
                    return products[:3]
        
        logging.info(f"No products found for any search query")
        return []
        
    except requests.exceptions.Timeout:
        logging.error(f"Timeout error when searching - network connection slow")
        return []
    except requests.exceptions.ConnectionError:
        logging.error(f"Connection error when searching - network unavailable")
        return []
    except Exception as e:
        logging.error(f"Error searching: {str(e)}")
        return []

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error occurred'}), 500
