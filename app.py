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
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({'error': 'No image file selected'}), 400
        
        # Validate image file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if not (image_file.filename and '.' in image_file.filename and 
                image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'error': 'Invalid image format. Please upload PNG, JPG, JPEG, GIF, or WebP files.'}), 400
        
        # Convert image to base64
        image_data = image_file.read()
        base64_image = base64.b64encode(image_data).decode('utf-8')
        
        logging.info("Starting outfit analysis...")
        
        # Analyze image with GPT-4o Vision
        fashion_items = analyze_image_with_gpt4o(base64_image)
        
        if not fashion_items:
            return jsonify({'error': 'Could not analyze the outfit. Please try with a clearer image.'}), 400
        
        logging.info(f"Fashion items detected: {fashion_items}")
        
        # Search for similar products
        search_results = search_similar_products(fashion_items)
        
        return jsonify({
            'fashion_items': fashion_items,
            'search_results': search_results
        })
        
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
    "top": "description of top/shirt/blouse etc.",
    "bottom": "description of pants/skirt/shorts etc.",
    "footwear": "description of shoes/sandals/boots etc.",
    "jewelry": "description of jewelry/accessories",
    "style": "overall style (e.g. ethnic, casual, formal, bohemian, etc.)"
}

If any category is not visible or not applicable, use "not visible" as the value. Be specific and descriptive for search purposes, including colors, patterns, and style details."""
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
    
    # Sites to search
    sites = ["myntra.com", "ajio.com"]
    
    for category, description in fashion_items.items():
        if description and description.lower() != "not visible":
            logging.info(f"Searching for {category}: {description}")
            
            category_results = []
            
            for site in sites:
                try:
                    # Search on each site
                    products = search_products_on_site(description, site)
                    category_results.extend(products)
                    
                    # Stop if we have enough results
                    if len(category_results) >= 3:
                        break
                        
                except Exception as e:
                    logging.error(f"Error searching {site} for {category}: {str(e)}")
                    continue
            
            # Take top 3 results
            search_results[category] = category_results[:3]
    
    return search_results

def search_products_on_site(description, site):
    """Search for products on a specific site using SerpAPI"""
    try:
        query = f"{description} site:{site}"
        
        params = {
            'engine': 'google_shopping',
            'q': query,
            'api_key': SERP_API_KEY,
            'num': 3,
            'gl': 'in',  # India
            'hl': 'en'
        }
        
        response = requests.get('https://serpapi.com/search', params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        products = []
        shopping_results = data.get('shopping_results', [])
        
        for result in shopping_results[:3]:
            try:
                product = {
                    'title': result.get('title', 'Product'),
                    'image': result.get('thumbnail', ''),
                    'link': result.get('link', ''),
                    'price': result.get('price', 'Price not available'),
                    'source': result.get('source', site)
                }
                products.append(product)
            except Exception as e:
                logging.error(f"Error parsing product result: {str(e)}")
                continue
        
        logging.info(f"Found {len(products)} products on {site}")
        return products
        
    except Exception as e:
        logging.error(f"Error searching {site}: {str(e)}")
        return []

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error occurred'}), 500
