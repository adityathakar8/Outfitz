// Get That Look - JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    console.log('Script loaded successfully');
    
    const uploadForm = document.getElementById('uploadForm');
    const uploadArea = document.getElementById('uploadArea');
    const imageInput = document.getElementById('imageInput');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = document.getElementById('previewImg');
    const loadingSection = document.getElementById('loadingSection');
    const errorSection = document.getElementById('errorSection');
    const resultsSection = document.getElementById('resultsSection');
    const resultsContainer = document.getElementById('resultsContainer');
    
    console.log('All elements found:', {
        uploadForm: !!uploadForm,
        uploadArea: !!uploadArea,
        imageInput: !!imageInput,
        imagePreview: !!imagePreview,
        previewImg: !!previewImg
    });

    // Drag and drop functionality
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    uploadArea.addEventListener('click', () => {
        console.log('Upload area clicked');
        imageInput.click();
    });

    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    uploadForm.addEventListener('submit', handleFormSubmit);

    function handleFileSelect(file) {
        console.log('File selected:', file.name, file.type, file.size);
        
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
        const reader = new FileReader();
        reader.onload = (e) => {
            console.log('File read successfully');
            previewImg.src = e.target.result;
            imagePreview.classList.remove('d-none');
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
        
        if (!imageInput.files.length) {
            console.log('No file selected');
            showError('Please select an image first.');
            return;
        }

        console.log('Starting analysis...');
        showLoading();
        hideError();
        hideResults();

        const formData = new FormData();
        formData.append('image', imageInput.files[0]);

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
        const { fashion_items, search_results } = data;
        
        resultsContainer.innerHTML = '';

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
        imageInput.value = '';
        imagePreview.classList.add('d-none');
        hideError();
        hideResults();
    };
});
