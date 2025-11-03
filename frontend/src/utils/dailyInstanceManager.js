/**
 * ULTIMATE Daily.co Instance Manager
 * Time-based singleton with complete Daily.co reset
 * Prevents "Duplicate DailyIframe instances are not allowed" error
 */

import DailyIframe from '@daily-co/daily-js';

class DailyInstanceManager {
  constructor() {
    this.currentCallObject = null;
    this.currentRoomUrl = null;
    this.currentToken = null;
    this.isJoining = false;
    this.lastCreationTime = 0;
    this.MINIMUM_CREATION_INTERVAL = 5000; // 5 seconds between creations
  }

  /**
   * AGGRESSIVE: Destroy ALL Daily.co instances globally
   */
  destroyAllInstances() {
    console.log('🔥 AGGRESSIVE CLEANUP: Destroying ALL Daily.co instances');
    
    // Clear our known instance
    if (this.currentCallObject) {
      try {
        this.currentCallObject.destroy();
        console.log('✅ Destroyed known instance');
      } catch (error) {
        console.warn('⚠️ Error destroying known instance:', error);
      }
    }
    
    // AGGRESSIVE: Find and destroy ALL Daily.co CallObjects in the DOM
    try {
      // Find all Daily.co iframes and remove them
      const dailyIframes = document.querySelectorAll('iframe[src*="daily.co"], iframe[src*="daily"]');
      dailyIframes.forEach((iframe, index) => {
        try {
          iframe.remove();
          console.log(`🗑️ Removed Daily.co iframe ${index + 1}`);
        } catch (error) {
          console.warn(`Error removing iframe ${index + 1}:`, error);
        }
      });

      // Clear any Daily.co containers
      const dailyContainers = document.querySelectorAll('[id*="daily"], [class*="daily"]');
      dailyContainers.forEach((container, index) => {
        if (container.innerHTML.includes('daily') || container.src?.includes('daily')) {
          try {
            container.innerHTML = '';
            console.log(`🧹 Cleared Daily.co container ${index + 1}`);
          } catch (error) {
            console.warn(`Error clearing container ${index + 1}:`, error);
          }
        }
      });

      // Try to access Daily.co global instances (if any)
      if (window.Daily && typeof window.Daily.getCallObjectList === 'function') {
        const callObjects = window.Daily.getCallObjectList();
        callObjects.forEach((callObj, index) => {
          try {
            callObj.destroy();
            console.log(`🔥 Destroyed global Daily.co instance ${index + 1}`);
          } catch (error) {
            console.warn(`Error destroying global instance ${index + 1}:`, error);
          }
        });
      }
    } catch (error) {
      console.warn('⚠️ Error during aggressive cleanup:', error);
    }
    
    // Force clear our state
    this.currentCallObject = null;
    this.currentRoomUrl = null;
    this.currentToken = null;
    this.isJoining = false;
    
    console.log('💀 AGGRESSIVE CLEANUP COMPLETE - All Daily.co instances destroyed');
  }

  /**
   * Destroy the current call object if it exists
   */
  destroyCurrent() {
    // Use aggressive cleanup instead
    this.destroyAllInstances();
  }

  /**
   * ULTIMATE: Time-based singleton with complete Daily.co reset
   */
  async createCallObject(roomUrl, token, options = {}) {
    const now = Date.now();
    
    // Enforce minimum time interval between creations
    if (now - this.lastCreationTime < this.MINIMUM_CREATION_INTERVAL) {
      const waitTime = this.MINIMUM_CREATION_INTERVAL - (now - this.lastCreationTime);
      console.log(`⏳ RATE LIMIT: Waiting ${waitTime}ms before creating new call object`);
      throw new Error(`Bitte warten Sie ${Math.ceil(waitTime/1000)} Sekunden vor dem nächsten Stream-Versuch.`);
    }

    // Prevent multiple simultaneous calls
    if (this.isJoining) {
      console.log('⏳ DailyInstanceManager: Already joining, rejecting new request');
      throw new Error('Ein Stream wird bereits gestartet. Bitte warten Sie.');
    }

    // ULTIMATE RESET: Complete Daily.co library reset
    return this.performUltimateReset(roomUrl, token, options);
  }

  /**
   * Perform ultimate Daily.co reset and recreation
   */
  async performUltimateReset(roomUrl, token, options = {}) {
    console.log('🔥 ULTIMATE RESET: Performing complete Daily.co reset');
    
    try {
      this.isJoining = true;

      // Step 1: Destroy everything we know about
      this.destroyAllInstances();
      
      // Step 2: Force reload Daily.co library
      await this.reloadDailyLibrary();
      
      // Step 3: Wait for complete reset
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Step 4: Try creating call object
      console.log('🔄 ULTIMATE: Creating call object after complete reset');
      
      const callObject = DailyIframe.createCallObject({
        url: roomUrl,
        showLeaveButton: false,
        showFullscreenButton: true,
        theme: {
          accent: '#8B5CF6',
          accentText: '#FFFFFF',
          background: '#1F1F23',
          backgroundAccent: '#2D2D37',
          baseText: '#FFFFFF',
          border: '#404040',
          mainAreaBg: '#1F1F23',
          mainAreaBgAccent: '#2D2D37',
          supportiveText: '#A0A0A0'
        },
        ...options
      });

      this.currentCallObject = callObject;
      this.currentRoomUrl = roomUrl;
      this.currentToken = token;
      this.lastCreationTime = Date.now();
      this.isJoining = false;

      console.log('✅ ULTIMATE SUCCESS: Call object created after complete reset');
      return callObject;
      
    } catch (error) {
      console.error('❌ ULTIMATE FAILURE:', error);
      this.isJoining = false;
      
      if (error.message.includes('Duplicate')) {
        throw new Error('Daily.co Konflikt erkannt. Bitte aktualisieren Sie die Seite komplett (F5) und versuchen Sie es erneut.');
      }
      throw error;
    }
  }

  /**
   * Force reload Daily.co library
   */
  async reloadDailyLibrary() {
    try {
      console.log('🔄 Reloading Daily.co library...');
      
      // Try to reset Daily.co internal state
      if (window.Daily) {
        // Clear any internal Daily.co state
        if (typeof window.Daily.reset === 'function') {
          window.Daily.reset();
          console.log('✅ Daily.co internal state reset');
        }
        
        // Clear global call objects
        if (typeof window.Daily.getCallObjectList === 'function') {
          const callObjects = window.Daily.getCallObjectList();
          for (const obj of callObjects) {
            try {
              obj.destroy();
              console.log('🗑️ Destroyed global call object');
            } catch (e) {
              console.warn('Error destroying global object:', e);
            }
          }
        }
      }
      
    } catch (error) {
      console.warn('⚠️ Daily.co library reload error:', error);
    }
  }

  /**
   * Join a call with the current call object
   */
  async joinCall(roomUrl, token) {
    if (!this.currentCallObject) {
      throw new Error('No call object available. Create one first.');
    }

    try {
      console.log('🔗 DailyInstanceManager: Joining call...');
      await this.currentCallObject.join({
        url: roomUrl,
        token: token
      });
      
      this.isJoining = false;
      console.log('✅ DailyInstanceManager: Successfully joined call');
      return this.currentCallObject;
    } catch (error) {
      console.error('❌ DailyInstanceManager: Failed to join call:', error);
      this.isJoining = false;
      // Clean up on failure
      this.destroyCurrent();
      throw error;
    }
  }

  /**
   * Leave and destroy the current call
   */
  async leaveCall() {
    if (this.currentCallObject) {
      try {
        console.log('🚪 DailyInstanceManager: Leaving call...');
        await this.currentCallObject.leave();
        console.log('✅ DailyInstanceManager: Left call successfully');
      } catch (error) {
        console.warn('⚠️ DailyInstanceManager: Error leaving call:', error);
      } finally {
        this.destroyCurrent();
      }
    }
  }

  /**
   * Get the current call object
   */
  getCurrentCallObject() {
    return this.currentCallObject;
  }

  /**
   * Check if currently in a call
   */
  isInCall() {
    return this.currentCallObject !== null;
  }

  /**
   * Get current room info
   */
  getCurrentRoomInfo() {
    return {
      roomUrl: this.currentRoomUrl,
      token: this.currentToken,
      isJoining: this.isJoining
    };
  }
}

// Export singleton instance
export const dailyManager = new DailyInstanceManager();

// CRITICAL: Ultimate cleanup on window load with duplicate detection
if (typeof window !== 'undefined') {
  window.addEventListener('load', () => {
    console.log('🔥 Window loaded - performing ultimate Daily.co cleanup');
    dailyManager.destroyAllInstances();
    
    // Set flag to detect if we just refreshed due to Daily.co issues
    const dailyRefreshFlag = sessionStorage.getItem('dailyRefreshFlag');
    if (dailyRefreshFlag) {
      console.log('🔄 Detected previous Daily.co refresh - ensuring clean state');
      sessionStorage.removeItem('dailyRefreshFlag');
      // Extra cleanup after refresh
      setTimeout(() => {
        dailyManager.destroyAllInstances();
      }, 1000);
    }
  });
  
  // Also cleanup before unload
  window.addEventListener('beforeunload', () => {
    console.log('🔥 Window unloading - cleaning up Daily.co instances');
    dailyManager.destroyAllInstances();
  });
  
  // Add emergency refresh function
  window.emergencyDailyRefresh = () => {
    console.log('🚨 EMERGENCY: Daily.co refresh triggered');
    sessionStorage.setItem('dailyRefreshFlag', 'true');
    window.location.reload();
  };
}

export default dailyManager;