// Chat API Call - Frontend
const API_BASE_URL = 'http://localhost:8000';

class ChatAPIClient {
  constructor() {
    this.baseUrl = API_BASE_URL;
  }
  
  async sendMessage(message, userId = 'anonymous') {
    try {
      const response = await fetch(`${this.baseUrl}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: message,
          user_id: userId
        })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  }
  
  async submitFeedback(answerId, rating, comment = '') {
    try {
      const response = await fetch(`${this.baseUrl}/api/feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          answer_id: answerId,
          rating: rating,
          comment: comment
        })
      });
      
      return await response.json();
    } catch (error) {
      console.error('Error submitting feedback:', error);
      throw error;
    }
  }
  
  async getChatHistory(userId) {
    try {
      const response = await fetch(`${this.baseUrl}/api/history/${userId}`);
      return await response.json();
    } catch (error) {
      console.error('Error getting history:', error);
      throw error;
    }
  }
}

// Usage:
const api = new ChatAPIClient();
api.sendMessage('Хүйсийн тэгш байдал гэж юу вэ?')
  .then(response => console.log(response))
  .catch(error => console.error(error));
