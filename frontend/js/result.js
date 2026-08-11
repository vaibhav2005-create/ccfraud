// result.js - Handles rendering of the prediction result

document.addEventListener('DOMContentLoaded', () => {
    const resultCard = document.getElementById('resultCard');
    const resultIcon = document.getElementById('resultIcon');
    const resultTitle = document.getElementById('resultTitle');
    const resultSubtitle = document.getElementById('resultSubtitle');
    const probabilityValue = document.getElementById('probabilityValue');
    const riskValue = document.getElementById('riskValue');
    
    // Summary Fields
    const summaryAmount = document.getElementById('summaryAmount');
    const summaryMerchant = document.getElementById('summaryMerchant');
    const summaryType = document.getElementById('summaryType');
    const summaryLocation = document.getElementById('summaryLocation');
    const summaryInternational = document.getElementById('summaryInternational');
    const summaryAlgorithm = document.getElementById('summaryAlgorithm');
    
    // New Sections
    const flagReasonsContainer = document.getElementById('flagReasonsContainer');
    const flagReasonsList = document.getElementById('flagReasonsList');
    const recommendedActionText = document.getElementById('recommendedActionText');

    // Retrieve result from sessionStorage
    const resultDataStr = sessionStorage.getItem('fraudPredictionResult');

    if (!resultDataStr) {
        window.location.href = 'predict.html';
        return;
    }

    try {
        const data = JSON.parse(resultDataStr);
        const inputData = data.inputData || {};

        // Render based on prediction
        if (data.prediction === 'fraud') {
            resultCard.classList.add('status-fraud');
            resultCard.classList.remove('status-genuine');
            resultIcon.innerHTML = '<i class="ph ph-warning-octagon"></i>';
            resultTitle.textContent = 'FRAUD DETECTED';
            resultSubtitle.textContent = 'This transaction exhibits highly suspicious patterns.';
            flagReasonsContainer.style.display = 'block'; // Show reasons for fraud
        } else {
            resultCard.classList.add('status-genuine');
            resultCard.classList.remove('status-fraud');
            resultIcon.innerHTML = '<i class="ph ph-check-circle"></i>';
            resultTitle.textContent = 'TRANSACTION APPEARS GENUINE';
            resultSubtitle.textContent = 'This transaction appears normal and safe to process.';
            flagReasonsContainer.style.display = 'none'; // Hide reasons for genuine
        }

        // Handle Probability Carefully
        // fraud_probability is now sent as a proper percentage from backend (e.g., 87.4)
        let probNum = data.fraud_probability !== undefined ? data.fraud_probability : data.raw_probability;
        if (probNum !== undefined && probNum !== null) {
            probNum = parseFloat(probNum);
            probabilityValue.textContent = `${probNum.toFixed(1)}%`;
        } else {
            probabilityValue.textContent = '--%';
        }
        
        // Risk Level
        riskValue.textContent = data.risk_level || '--';

        // Populate Summary
        if (inputData.amount) {
            summaryAmount.textContent = '₹' + parseFloat(inputData.amount).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        }
        summaryMerchant.textContent = inputData.merchant || '--';
        summaryType.textContent = inputData.type || '--';
        summaryLocation.textContent = inputData.location || '--';
        summaryInternational.textContent = inputData.international || '--';

        if (data.algorithm_used || inputData.algorithm) {
            const algoVal = data.algorithm_used || (inputData.algorithm || '').toUpperCase();
            const algoNames = {
                'KNN': 'K-Nearest Neighbor (KNN)',
                'LR': 'Logistic Regression',
                'SVM': 'Support Vector Machine (SVM)',
                'DT': 'Decision Tree'
            };
            summaryAlgorithm.textContent = algoNames[algoVal] || algoVal;
        }

        // Generate Flag Reasons (Rule-based transparent explainability)
        flagReasonsList.innerHTML = '';
        if (data.prediction === 'fraud') {
            const reasons = [];
            
            if (parseFloat(inputData.amount) > 15000) {
                reasons.push('Unusually high transaction amount');
            }
            if (inputData.international === 'Yes') {
                reasons.push('International transaction');
            }
            if (inputData.type === 'ATM') {
                reasons.push('High-risk transaction type (ATM)');
            }
            if (inputData.merchant === 'Electronics') {
                reasons.push('High-risk merchant category (Electronics)');
            }
            if (inputData.location === 'Mumbai' || inputData.location === 'Lucknow') {
                reasons.push('Transaction in historical high-fraud region');
            }
            
            // Fallback reason if model caught something subtle
            if (reasons.length === 0) {
                reasons.push('Unusual transaction pattern detected by ML model');
            }
            
            reasons.forEach(reason => {
                const li = document.createElement('li');
                li.textContent = reason;
                flagReasonsList.appendChild(li);
            });
        }

        // Recommend Action
        const rl = (data.risk_level || '').toUpperCase();
        if (rl === 'LOW') {
            recommendedActionText.textContent = "Transaction appears normal. No additional action required.";
        } else if (rl === 'MEDIUM') {
            recommendedActionText.textContent = "Consider additional verification if amount exceeds limits.";
        } else if (rl === 'HIGH') {
            recommendedActionText.textContent = "Review the transaction and verify the customer.";
        } else if (rl === 'CRITICAL') {
            recommendedActionText.textContent = "Temporarily hold the transaction and require secondary verification.";
        } else {
            recommendedActionText.textContent = "--";
        }

    } catch (error) {
        console.error("Error parsing result data:", error);
        // window.location.href = 'predict.html';
    }
});
