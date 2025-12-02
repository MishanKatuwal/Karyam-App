// Base API URL
const API_BASE_URL = 'http://localhost:8000/api';

// Helper function to handle API errors
function handleApiError(error) {
    console.error('API Error:', error);
    
    if (error.response) {
        // The request was made and the server responded with a status code
        // that falls out of the range of 2xx
        console.error('Response data:', error.response.data);
        console.error('Response status:', error.response.status);
        
        // Handle token expiration
        if (error.response.status === 401) {
            // Try to refresh the token
            if (error.config.url !== `${API_BASE_URL}/token/refresh/`) {
                return refreshToken().then(response => {
                    // Update the token
                    localStorage.setItem('token', response.access);
                    
                    // Retry the original request
                    const originalRequest = error.config;
                    originalRequest.headers['Authorization'] = `Bearer ${response.access}`;
                    return axios(originalRequest);
                }).catch(refreshError => {
                    // If refresh token fails, logout the user
                    localStorage.removeItem('token');
                    localStorage.removeItem('refreshToken');
                    localStorage.removeItem('user');
                    window.location.href = 'login.html';
                    return Promise.reject(refreshError);
                });
            }
        }
    } else if (error.request) {
        // The request was made but no response was received
        console.error('Request:', error.request);
    } else {
        // Something happened in setting up the request that triggered an Error
        console.error('Error message:', error.message);
    }
    
    return Promise.reject(error);
}

// Create axios instance with default config
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add request interceptor to add auth token
api.interceptors.request.use(
    config => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    error => Promise.reject(error)
);

// Add response interceptor to handle errors
api.interceptors.response.use(
    response => response,
    handleApiError
);

// Function to refresh the token
async function refreshToken() {
    const refreshToken = localStorage.getItem('refreshToken');
    if (!refreshToken) {
        throw new Error('No refresh token available');
    }
    
    const response = await axios.post(`${API_BASE_URL}/token/refresh/`, {
        refresh: refreshToken
    });
    
    return response.data;
}

// Authentication API functions
async function login(email, password) {
    const response = await api.post('/token/', {
        email,
        password
    });
    
    return response.data;
}

async function register(userData) {
    const response = await api.post('/users/', userData);
    return response.data;
}

async function getUserProfile() {
    const response = await api.get('/users/me/');
    return response.data;
}

async function updateUserProfile(profileData) {
    const response = await api.patch('/users/me/', profileData);
    return response.data;
}

// Job API functions
async function getJobs(params = {}) {
    const response = await api.get('/jobs/', { params });
    return response.data;
}

async function getJob(jobId) {
    const response = await api.get(`/jobs/${jobId}/`);
    return response.data;
}

async function createJob(jobData) {
    const response = await api.post('/jobs/', jobData);
    return response.data;
}

async function updateJob(jobId, jobData) {
    const response = await api.patch(`/jobs/${jobId}/`, jobData);
    return response.data;
}

async function deleteJob(jobId) {
    const response = await api.delete(`/jobs/${jobId}/`);
    return response.data;
}

// Bid API functions
async function getBids(params = {}) {
    const response = await api.get('/bids/', { params });
    return response.data;
}

async function createBid(bidData) {
    const response = await api.post('/bids/', bidData);
    return response.data;
}

async function acceptBid(bidId) {
    const response = await api.post(`/bids/${bidId}/accept/`);
    return response.data;
}

async function rejectBid(bidId) {
    const response = await api.post(`/bids/${bidId}/reject/`);
    return response.data;
}

// Message API functions
async function getConversations() {
    const response = await api.get('/messages/conversations/');
    return response.data;
}

async function getMessages(conversationId) {
    const response = await api.get('/messages/messages/', {
        params: { conversation: conversationId }
    });
    return response.data;
}

async function sendMessage(messageData) {
    const response = await api.post('/messages/messages/', messageData);
    return response.data;
}

async function markMessagesAsRead(conversationId) {
    const response = await api.post('/messages/messages/mark_as_read/', {
        conversation_id: conversationId
    });
    return response.data;
}

// Payment API functions
async function getPayments() {
    const response = await api.get('/payments/');
    return response.data;
}

async function createPayment(paymentData) {
    const response = await api.post('/payments/', paymentData);
    return response.data;
}

async function completePayment(paymentId) {
    const response = await api.post(`/payments/${paymentId}/complete/`);
    return response.data;
}

// Review API functions
async function getReviews(params = {}) {
    const response = await api.get('/reviews/', { params });
    return response.data;
}

async function createReview(reviewData) {
    const response = await api.post('/reviews/', reviewData);
    return response.data;
}

// Notification API functions
async function getNotifications() {
    const response = await api.get('/notifications/');
    return response.data;
}

async function markNotificationAsRead(notificationId) {
    const response = await api.post(`/notifications/${notificationId}/mark_as_read/`);
    return response.data;
}

async function markAllNotificationsAsRead() {
    const response = await api.post('/notifications/mark_all_as_read/');
    return response.data;
}