/**
 * Local Connect+ API Client
 * Handles all backend API interactions
 */

const API_BASE = 'http://localhost:5000/api';

class LocalConnectAPI {
    constructor(baseUrl = API_BASE) {
        this.baseUrl = baseUrl;
    }

    async request(endpoint, options = {}) {
        try {
            const response = await fetch(`${this.baseUrl}${endpoint}`, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                throw new Error(`API Error: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API Request failed:', error);
            throw error;
        }
    }

    // Products API
    async getProducts(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/products?${query}`);
    }

    async getProduct(id) {
        return this.request(`/products/${id}`);
    }

    async getFeaturedProducts(limit = 8) {
        return this.request(`/products/featured?limit=${limit}`);
    }

    async getCategories() {
        return this.request('/products/categories');
    }

    async getSellerProducts(sellerId) {
        return this.request(`/products/seller/${sellerId}`);
    }

    // ML API
    async getRecommendations(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/ml/recommendations?${query}`);
    }

    async getDemandForecast(productId, days = 7) {
        return this.request(`/ml/demand-forecast/${productId}?days=${days}`);
    }

    async getPricingAnalysis(productId) {
        return this.request(`/ml/pricing-analysis/${productId}`);
    }

    async getSellerInsights(sellerId) {
        return this.request(`/ml/seller-insights/${sellerId}`);
    }
}

// Global API instance
const api = new LocalConnectAPI();

// Export for use
window.LocalConnectAPI = LocalConnectAPI;
window.api = api;
