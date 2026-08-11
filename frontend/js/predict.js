// predict.js - Handles form submission and API communication

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('predictionForm');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toastMsg');
    const fillDemoBtn = document.getElementById('fillDemoBtn');

    // API Endpoint: Use relative for Render, but fallback to localhost if testing via file://
    const API_URL = window.location.protocol === 'file:' || (window.location.hostname === '127.0.0.1' && window.location.port !== '5000')
        ? 'http://127.0.0.1:5000/api/predict' 
        : '/api/predict';

    // Show Toast Notification
    const showToast = (message, type = 'error') => {
        toastMsg.textContent = message;
        
        if (type === 'error') {
            toast.style.backgroundColor = 'var(--fraud)';
        } else {
            toast.style.backgroundColor = 'var(--warning)';
        }
        
        toast.classList.add('show');
        
        setTimeout(() => {
            toast.classList.remove('show');
        }, 4000);
    };

    // Fill Demo Data
    if (fillDemoBtn) {
        fillDemoBtn.addEventListener('click', () => {
            // Randomly fill with either likely fraud or likely genuine data from the dataset
            const isFraudulent = Math.random() > 0.5;
            
            if (isFraudulent) {
                // E.g., based on T0002, T0005, T0012
                document.getElementById('amount').value = (Math.random() * 50000 + 30000).toFixed(2); // High amount
                document.getElementById('merchant').value = ['Fashion', 'Medical', 'Travel'][Math.floor(Math.random()*3)];
                document.getElementById('type').value = ['POS', 'Online', 'ATM'][Math.floor(Math.random()*3)];
                document.getElementById('location').value = ['Lucknow', 'Mumbai', 'Kanpur'][Math.floor(Math.random()*3)];
                document.getElementById('international').value = 'Yes';
                
                showToast('Filled with high-risk demo data', 'warning');
            } else {
                // E.g., based on T0001, T0004, T0006
                document.getElementById('amount').value = (Math.random() * 8000 + 500).toFixed(2); // Lower amount
                document.getElementById('merchant').value = ['Restaurant', 'Medical', 'Fuel', 'Grocery'][Math.floor(Math.random()*4)];
                document.getElementById('type').value = ['Online', 'POS', 'ATM'][Math.floor(Math.random()*3)];
                document.getElementById('location').value = ['Noida', 'Delhi', 'Lucknow'][Math.floor(Math.random()*3)];
                document.getElementById('international').value = 'No';
                
                showToast('Filled with low-risk demo data', 'warning');
            }
        });
    }

    // Handle Form Submit
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Gather data
            const formData = {
                algorithm: document.getElementById('algorithm').value,
                amount: document.getElementById('amount').value,
                merchant: document.getElementById('merchant').value,
                type: document.getElementById('type').value,
                location: document.getElementById('location').value,
                international: document.getElementById('international').value
            };
            
            // Validate (basic)
            if (Object.values(formData).some(val => val === '')) {
                showToast('Please fill all fields');
                return;
            }

            // Show Loading
            loadingOverlay.classList.add('active');

            try {
                // Fetch API
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(formData)
                });

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(data.error || 'Prediction failed');
                }

                // Add original input data to response for the result page
                data.inputData = formData;

                // Save to sessionStorage and redirect
                sessionStorage.setItem('fraudPredictionResult', JSON.stringify(data));
                
                // Add a small artificial delay to show the nice loading animation
                setTimeout(() => {
                    window.location.href = '/result';
                }, 800);

            } catch (error) {
                console.error('Error:', error);
                loadingOverlay.classList.remove('active');
                
                if (error.message === 'Failed to fetch') {
                    showToast('Cannot connect to backend. Is Flask running?');
                } else {
                    showToast(error.message);
                }
            }
        });
    }
});
