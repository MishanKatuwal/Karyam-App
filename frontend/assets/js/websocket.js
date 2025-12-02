class ChatWebSocket {
    constructor(conversationId) {
        this.conversationId = conversationId;
        this.socket = null;
        this.messageCallbacks = [];
        this.connectionCallbacks = {
            open: [],
            close: [],
            error: []
        };
        this.userId = JSON.parse(localStorage.getItem('user') || '{}').id;
    }
    
    connect() {
        // Close existing connection if any
        if (this.socket) {
            this.socket.close();
        }
        
        // Create new WebSocket connection
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.hostname === 'localhost' ? 'localhost:8000' : window.location.host;
        const wsUrl = `${protocol}//${host}/ws/chat/${this.conversationId}/`;
        
        this.socket = new WebSocket(wsUrl);
        
        // Set up event handlers
        this.socket.onopen = (event) => {
            console.log('WebSocket connection established');
            this.connectionCallbacks.open.forEach(callback => callback(event));
        };
        
        this.socket.onclose = (event) => {
            console.log('WebSocket connection closed');
            this.connectionCallbacks.close.forEach(callback => callback(event));
        };
        
        this.socket.onerror = (event) => {
            console.error('WebSocket error:', event);
            this.connectionCallbacks.error.forEach(callback => callback(event));
        };
        
        this.socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                console.log('WebSocket message received:', data);
                this.messageCallbacks.forEach(callback => callback(data));
            } catch (error) {
                console.error('Error parsing WebSocket message:', error);
            }
        };
    }
    
    disconnect() {
        if (this.socket) {
            this.socket.close();
            this.socket = null;
        }
    }
    
    sendMessage(message) {
        if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
            console.error('WebSocket is not connected');
            return false;
        }
        
        const messageData = {
            message: message,
            user_id: this.userId
        };
        
        this.socket.send(JSON.stringify(messageData));
        return true;
    }
    
    onMessage(callback) {
        this.messageCallbacks.push(callback);
    }
    
    onOpen(callback) {
        this.connectionCallbacks.open.push(callback);
    }
    
    onClose(callback) {
        this.connectionCallbacks.close.push(callback);
    }
    
    onError(callback) {
        this.connectionCallbacks.error.push(callback);
    }
    
    removeMessageCallback(callback) {
        this.messageCallbacks = this.messageCallbacks.filter(cb => cb !== callback);
    }
    
    removeConnectionCallback(type, callback) {
        if (this.connectionCallbacks[type]) {
            this.connectionCallbacks[type] = this.connectionCallbacks[type].filter(cb => cb !== callback);
        }
    }
}