// API client for communicating with Flask backend
const API_BASE_URL = 'https://zmhqivcvld1e.manus.space/api';

class ApiClient {
  constructor() {
    this.token = localStorage.getItem('auth_token');
  }

  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('auth_token', token);
    } else {
      localStorage.removeItem('auth_token');
    }
  }

  getHeaders() {
    const headers = {
      'Content-Type': 'application/json',
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    return headers;
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
      headers: this.getHeaders(),
      ...options,
    };

    try {
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || `HTTP error! status: ${response.status}`);
      }

      return data;
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // Auth methods
  async register(userData) {
    return this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async login(credentials) {
    const response = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
    
    if (response.token) {
      this.setToken(response.token);
    }
    
    return response;
  }

  async getCurrentUser() {
    return this.request('/auth/me');
  }

  logout() {
    this.setToken(null);
  }

  // Contact methods
  async getContacts(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return this.request(`/contacts${queryString ? `?${queryString}` : ''}`);
  }

  async createContact(contactData) {
    return this.request('/contacts', {
      method: 'POST',
      body: JSON.stringify(contactData),
    });
  }

  async updateContact(contactId, updates) {
    return this.request(`/contacts/${contactId}`, {
      method: 'PUT',
      body: JSON.stringify(updates),
    });
  }

  async deleteContact(contactId) {
    return this.request(`/contacts/${contactId}`, {
      method: 'DELETE',
    });
  }

  async getContactStats() {
    return this.request('/contacts/stats');
  }

  async importContacts(csvContent, mapping = null) {
    return this.request('/contacts/import', {
      method: 'POST',
      body: JSON.stringify({ csv_content: csvContent, mapping }),
    });
  }

  async exportContacts(filters = {}) {
    const queryString = new URLSearchParams(filters).toString();
    return this.request(`/contacts/export${queryString ? `?${queryString}` : ''}`);
  }

  // Campaign methods
  async getCampaigns(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return this.request(`/campaigns${queryString ? `?${queryString}` : ''}`);
  }

  async createCampaign(campaignData) {
    return this.request('/campaigns', {
      method: 'POST',
      body: JSON.stringify(campaignData),
    });
  }

  async updateCampaign(campaignId, updates) {
    return this.request(`/campaigns/${campaignId}`, {
      method: 'PUT',
      body: JSON.stringify(updates),
    });
  }

  async deleteCampaign(campaignId) {
    return this.request(`/campaigns/${campaignId}`, {
      method: 'DELETE',
    });
  }

  async sendCampaign(campaignId, contactIds = null) {
    return this.request(`/campaigns/${campaignId}/send`, {
      method: 'POST',
      body: JSON.stringify({ contact_ids: contactIds }),
    });
  }

  async scheduleCampaign(campaignId, scheduledAt, contactIds = null) {
    return this.request(`/campaigns/${campaignId}/schedule`, {
      method: 'POST',
      body: JSON.stringify({ 
        scheduled_at: scheduledAt,
        contact_ids: contactIds 
      }),
    });
  }

  async testCampaign(campaignId, testEmail) {
    return this.request(`/campaigns/${campaignId}/test`, {
      method: 'POST',
      body: JSON.stringify({ test_email: testEmail }),
    });
  }

  async getCampaignStats(campaignId) {
    return this.request(`/campaigns/${campaignId}/stats`);
  }

  async duplicateCampaign(campaignId, newName = null) {
    return this.request(`/campaigns/${campaignId}/duplicate`, {
      method: 'POST',
      body: JSON.stringify({ new_name: newName }),
    });
  }

  // Template methods
  async getTemplates(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return this.request(`/templates${queryString ? `?${queryString}` : ''}`);
  }

  async createTemplate(templateData) {
    return this.request('/templates', {
      method: 'POST',
      body: JSON.stringify(templateData),
    });
  }

  // Automation methods
  async getAutomations(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return this.request(`/automations${queryString ? `?${queryString}` : ''}`);
  }

  async createAutomation(automationData) {
    return this.request('/automations', {
      method: 'POST',
      body: JSON.stringify(automationData),
    });
  }

  // Landing page methods
  async getLandingPages(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    return this.request(`/landing-pages${queryString ? `?${queryString}` : ''}`);
  }

  async createLandingPage(landingPageData) {
    return this.request('/landing-pages', {
      method: 'POST',
      body: JSON.stringify(landingPageData),
    });
  }

  // Analytics methods
  async getDashboardAnalytics() {
    return this.request('/analytics/dashboard');
  }

  async getCampaignAnalytics() {
    return this.request('/analytics/campaigns');
  }

  // Health check
  async healthCheck() {
    return this.request('/health');
  }
}

// Create and export a singleton instance
const apiClient = new ApiClient();
export default apiClient;


// Additional automation methods for the existing ApiClient class
ApiClient.prototype.getAutomation = function(automationId) {
  return this.request(`/automations/${automationId}`);
};

ApiClient.prototype.updateAutomation = function(automationId, updates) {
  return this.request(`/automations/${automationId}`, {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
};

ApiClient.prototype.deleteAutomation = function(automationId) {
  return this.request(`/automations/${automationId}`, {
    method: 'DELETE',
  });
};

ApiClient.prototype.getAutomationSteps = function(automationId) {
  return this.request(`/automations/${automationId}/steps`);
};

ApiClient.prototype.addAutomationStep = function(automationId, stepData) {
  return this.request(`/automations/${automationId}/steps`, {
    method: 'POST',
    body: JSON.stringify(stepData),
  });
};

ApiClient.prototype.updateAutomationStep = function(stepId, updates) {
  return this.request(`/automation-steps/${stepId}`, {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
};

ApiClient.prototype.deleteAutomationStep = function(stepId) {
  return this.request(`/automation-steps/${stepId}`, {
    method: 'DELETE',
  });
};

ApiClient.prototype.activateAutomation = function(automationId) {
  return this.request(`/automations/${automationId}/activate`, {
    method: 'POST',
  });
};

ApiClient.prototype.deactivateAutomation = function(automationId) {
  return this.request(`/automations/${automationId}/deactivate`, {
    method: 'POST',
  });
};

ApiClient.prototype.getAutomationStats = function(automationId) {
  return this.request(`/automations/${automationId}/stats`);
};

ApiClient.prototype.triggerAutomation = function(contactId, triggerType, triggerData = null) {
  return this.request('/automations/trigger', {
    method: 'POST',
    body: JSON.stringify({
      contact_id: contactId,
      trigger_type: triggerType,
      trigger_data: triggerData,
    }),
  });
};

