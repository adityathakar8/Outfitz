// Get That Look - JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    console.log('Script loaded successfully');
    
    const uploadForm = document.getElementById('uploadForm');
    const outfitUploadArea = document.getElementById('outfitUploadArea');
    const selfieUploadArea = document.getElementById('selfieUploadArea');
    const outfitInput = document.getElementById('outfitInput');
    const selfieInput = document.getElementById('selfieInput');
    const outfitPreview = document.getElementById('outfitPreview');
    const selfiePreview = document.getElementById('selfiePreview');
    const outfitImg = document.getElementById('outfitImg');
    const selfieImg = document.getElementById('selfieImg');
    const analysisButtons = document.getElementById('analysisButtons');
    const loadingSection = document.getElementById('loadingSection');
    const errorSection = document.getElementById('errorSection');
    const resultsSection = document.getElementById('resultsSection');
    const resultsContainer = document.getElementById('resultsContainer');
    
    console.log('All elements found:', {
        uploadForm: !!uploadForm,
        outfitUploadArea: !!outfitUploadArea,
        selfieUploadArea: !!selfieUploadArea,
        outfitInput: !!outfitInput,
        selfieInput: !!selfieInput
    });

    // Drag and drop functionality for outfit
    outfitUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        outfitUploadArea.classList.add('dragover');
    });

    outfitUploadArea.addEventListener('dragleave', () => {
        outfitUploadArea.classList.remove('dragover');
    });

    outfitUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        outfitUploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0], 'outfit');
        }
    });

    outfitUploadArea.addEventListener('click', () => {
        console.log('Outfit area clicked');
        outfitInput.click();
    });

    outfitInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0], 'outfit');
        }
    });

    // Drag and drop functionality for selfie
    selfieUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        selfieUploadArea.classList.add('dragover');
    });

    selfieUploadArea.addEventListener('dragleave', () => {
        selfieUploadArea.classList.remove('dragover');
    });

    selfieUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        selfieUploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0], 'selfie');
        }
    });

    selfieUploadArea.addEventListener('click', () => {
        console.log('Selfie area clicked');
        selfieInput.click();
    });

    selfieInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0], 'selfie');
        }
    });

    uploadForm.addEventListener('submit', handleFormSubmit);

    function handleFileSelect(file, type) {
        console.log('File selected:', file.name, file.type, file.size, 'for', type);
        
        // Validate file type
        if (!file.type.startsWith('image/')) {
            console.log('Invalid file type');
            showError('Please select a valid image file.');
            return;
        }

        // Validate file size (max 10MB)
        if (file.size > 10 * 1024 * 1024) {
            console.log('File too large');
            showError('Image file is too large. Please select an image smaller than 10MB.');
            return;
        }

        console.log('File validation passed, reading file...');
        
        // Create a DataTransfer object to properly set the file input
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        
        if (type === 'outfit') {
            outfitInput.files = dataTransfer.files;
        } else if (type === 'selfie') {
            selfieInput.files = dataTransfer.files;
        }
        
        const reader = new FileReader();
        reader.onload = (e) => {
            console.log('File read successfully for', type);
            if (type === 'outfit') {
                outfitImg.src = e.target.result;
                outfitPreview.classList.remove('d-none');
            } else if (type === 'selfie') {
                selfieImg.src = e.target.result;
                selfiePreview.classList.remove('d-none');
            }
            
            // Show analysis buttons if at least outfit is uploaded
            if (outfitInput.files.length > 0) {
                analysisButtons.classList.remove('d-none');
            }
            
            hideError();
        };
        reader.onerror = (e) => {
            console.error('Error reading file:', e);
            showError('Error reading the image file.');
        };
        reader.readAsDataURL(file);
    }

    async function handleFormSubmit(e) {
        e.preventDefault();
        console.log('Form submitted');
        
        if (!outfitInput.files.length) {
            console.log('No outfit file selected');
            showError('Please select an outfit photo first.');
            return;
        }

        console.log('Starting analysis...');
        showLoading();
        hideError();
        hideResults();

        const formData = new FormData();
        formData.append('outfit_image', outfitInput.files[0]);
        
        // Add selfie if uploaded
        if (selfieInput.files.length > 0) {
            formData.append('selfie_image', selfieInput.files[0]);
            console.log('Including selfie for personalized analysis');
        }

        try {
            console.log('Sending request to /analyze_outfit');
            const response = await fetch('/analyze_outfit', {
                method: 'POST',
                body: formData
            });

            console.log('Response received:', response.status);
            const data = await response.json();
            console.log('Response data:', data);

            if (!response.ok) {
                throw new Error(data.error || 'Failed to analyze outfit');
            }

            displayResults(data);
        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An error occurred while analyzing your outfit. Please try again.');
        } finally {
            hideLoading();
        }
    }

    function displayResults(data) {
        console.log('Displaying results:', data);
        const { fashion_items, search_results, suitability } = data;
        
        resultsContainer.innerHTML = '';

        // Display suitability analysis if available
        if (suitability) {
            const suitabilityHtml = `
                <div class="card mb-4 border-success">
                    <div class="card-header bg-success text-white">
                        <h5 class="mb-0"><i class="fas fa-heart me-2"></i>Personalized Style Analysis</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-3 text-center">
                                <div class="display-6 text-success fw-bold">${suitability.rating}/10</div>
                                <small class="text-muted">Suitability Rating</small>
                            </div>
                            <div class="col-md-9">
                                <p class="mb-2"><strong>Skin Tone:</strong> ${suitability.skin_tone}</p>
                                <p class="mb-2"><strong>Face Shape:</strong> ${suitability.face_shape}</p>
                                <p class="mb-2"><strong>Color Match:</strong> ${suitability.color_match}</p>
                                <p class="mb-2"><strong>Style Match:</strong> ${suitability.style_match}</p>
                                <div class="alert alert-light mt-3 mb-0">
                                    <strong>Recommendation:</strong> ${suitability.recommendation}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            resultsContainer.innerHTML += suitabilityHtml;
        }

        // Display detected gender if available
        const detectedGender = fashion_items.gender;
        if (detectedGender) {
            const genderHtml = `
                <div class="alert alert-info mb-4">
                    <i class="fas fa-user me-2"></i>
                    <strong>Detected:</strong> ${detectedGender.charAt(0).toUpperCase() + detectedGender.slice(1)} outfit
                </div>
            `;
            resultsContainer.innerHTML += genderHtml;
        }

        const categories = {
            'top': { icon: 'fas fa-tshirt', title: 'Top' },
            'bottom': { icon: 'fas fa-tshirt', title: 'Bottom' },
            'footwear': { icon: 'fas fa-shoe-prints', title: 'Footwear' },
            'jewelry': { icon: 'fas fa-gem', title: 'Jewelry & Accessories' },
            'style': { icon: 'fas fa-palette', title: 'Overall Style' }
        };

        Object.keys(fashion_items).forEach(category => {
            if (category === 'gender') return; // Skip gender in category loop
            
            const description = fashion_items[category];
            const products = search_results[category] || [];
            
            if (description && description.toLowerCase() !== 'not visible') {
                const categoryHtml = createCategorySection(
                    categories[category] || { icon: 'fas fa-tags', title: category },
                    description,
                    products
                );
                resultsContainer.innerHTML += categoryHtml;
            }
        });

        resultsSection.classList.remove('d-none');
        
        // Smooth scroll to results
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth' });
        }, 100);
    }

    function createCategorySection(categoryInfo, description, products) {
        const productsHtml = products.length > 0 
            ? products.map(product => createProductCard(product)).join('')
            : '<div class="col-12"><p class="no-results text-center py-4">No similar products found for this item.</p></div>';

        return `
            <div class="category-section">
                <h4 class="category-title">
                    <i class="${categoryInfo.icon} fashion-icon"></i>${categoryInfo.title}
                </h4>
                <p class="text-muted mb-3"><strong>Detected:</strong> ${description}</p>
                <div class="row g-4">
                    ${productsHtml}
                </div>
            </div>
        `;
    }

    function createProductCard(product) {
        const imageUrl = product.image || 'https://via.placeholder.com/200x200?text=No+Image';
        const productTitle = product.title || 'Product';
        const productPrice = product.price || 'Price not available';
        const productLink = product.link || '#';
        const productSource = product.source || 'Store';
        const isBestMatch = product.is_best_match || false;

        const bestMatchBadge = isBestMatch ? 
            '<div class="badge bg-info text-dark mb-2"><i class="fas fa-search me-1"></i>Best match found</div>' : '';

        return `
            <div class="col-md-4">
                <div class="card product-card shadow-sm border-0 h-100">
                    <img src="${imageUrl}" class="card-img-top product-image" alt="${productTitle}" onerror="this.src='https://via.placeholder.com/200x200?text=No+Image'">
                    <div class="card-body d-flex flex-column">
                        ${bestMatchBadge}
                        <h6 class="card-title">${productTitle}</h6>
                        <p class="card-text text-success fw-bold">${productPrice}</p>
                        <p class="card-text"><small class="text-muted">from ${productSource}</small></p>
                        ${isBestMatch ? '<p class="text-sm text-muted fst-italic">Closest match for your style</p>' : ''}
                        <div class="mt-auto">
                            <a href="${productLink}" target="_blank" rel="noopener noreferrer" class="btn btn-shop-now btn-primary w-100">
                                <i class="fas fa-shopping-cart me-2"></i>Shop Now
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    function showLoading() {
        loadingSection.classList.remove('d-none');
    }

    function hideLoading() {
        loadingSection.classList.add('d-none');
    }

    function showError(message) {
        document.getElementById('errorMessage').textContent = message;
        errorSection.classList.remove('d-none');
    }

    function hideError() {
        errorSection.classList.add('d-none');
    }

    function hideResults() {
        resultsSection.classList.add('d-none');
    }

    window.resetUpload = function() {
        outfitInput.value = '';
        selfieInput.value = '';
        outfitPreview.classList.add('d-none');
        selfiePreview.classList.add('d-none');
        analysisButtons.classList.add('d-none');
        hideError();
        hideResults();
    };
});
