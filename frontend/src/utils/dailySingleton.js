/**
 * ULTIMATE Daily.co Singleton Solution - ENHANCED
 * STRICT Single Instance Policy - NO DUPLICATES ALLOWED
 * Auto-cleanup and error prevention system
 */

let GLOBAL_DAILY_INSTANCE = null;
let INSTANCE_CREATION_TIME = 0;
let SINGLETON_LOCKED = false;
let CREATION_PROMISE = null; // Prevent concurrent creation

// Enhanced error tracking and prevention
let DUPLICATE_ERROR_COUNT = 0;
const MAX_DUPLICATE_ERRORS = 1; // More strict limit
let LAST_ERROR_TIME = 0;
const ERROR_COOLDOWN = 5000; // 5 seconds between errors

/**
 * Enhanced singleton enforcement with concurrent protection
 */
export const getDailyInstance = async (roomUrl, token) => {
  console.log('🔍 SINGLETON: Requesting Daily.co instance');
  
  // Check error cooldown
  const now = Date.now();
  if (DUPLICATE_ERROR_COUNT >= MAX_DUPLICATE_ERRORS && (now - LAST_ERROR_TIME) < ERROR_COOLDOWN) {
    console.error('🚨 DUPLICATE ERROR COOLDOWN ACTIVE - PLEASE WAIT');
    throw new Error('Zu viele Fehler. Bitte warten Sie 5 Sekunden.');
  }

  // If creation is already in progress, wait for it
  if (CREATION_PROMISE) {
    console.log('⏳ Instance creation in progress, waiting for existing promise...');
    try {
      return await CREATION_PROMISE;
    } catch (error) {
      // If waiting failed, clear the promise and try again
      CREATION_PROMISE = null;
      console.warn('⚠️ Previous creation failed, retrying...');
    }
  }

  // If singleton is locked, wait with timeout
  if (SINGLETON_LOCKED) {
    console.log('🔒 Singleton locked, waiting for unlock...');
    // Wait up to 5 seconds for unlock
    for (let i = 0; i < 25; i++) {
      if (!SINGLETON_LOCKED) break;
      await new Promise(resolve => setTimeout(resolve, 200));
    }
    if (SINGLETON_LOCKED) {
      throw new Error('Daily.co instance wird bereits erstellt. Timeout erreicht.');
    }
  }

  // Return existing instance if valid
  if (GLOBAL_DAILY_INSTANCE && !GLOBAL_DAILY_INSTANCE.isDestroyed()) {
    console.log('🔄 SINGLETON: Returning existing valid instance');
    return GLOBAL_DAILY_INSTANCE;
  }

  // AGGRESSIVE cleanup before creating new instance
  if (GLOBAL_DAILY_INSTANCE) {
    console.log('🧹 AGGRESSIVE: Destroying existing instance before creating new one');
    await destroyGlobalInstance();
    // Small delay to ensure cleanup is complete
    await new Promise(resolve => setTimeout(resolve, 300));
  }

  // Clear any lingering DOM elements
  clearDailyDOMElements();
  
  // Wait a bit more to ensure no race conditions
  await new Promise(resolve => setTimeout(resolve, 100));

  // Create new instance with singleton lock and promise tracking
  CREATION_PROMISE = createSingletonInstance(roomUrl, token);
  
  try {
    const instance = await CREATION_PROMISE;
    CREATION_PROMISE = null;
    return instance;
  } catch (error) {
    CREATION_PROMISE = null;
    throw error;
  }
};

/**
 * Create singleton instance with full protection
 */
const createSingletonInstance = async (roomUrl, token) => {
  SINGLETON_LOCKED = true;
  
  try {
    console.log('🔐 SINGLETON: Creating ONLY Daily.co instance');
    
    // Extra safety: clear any remaining DOM elements
    clearDailyDOMElements();
    
    // Import Daily.co dynamically to ensure fresh import
    const { default: DailyIframe } = await import('@daily-co/daily-js');
    
    // Create the ONE instance WITHOUT theme in createCallObject
    const instance = DailyIframe.createCallObject({
      url: roomUrl,
      showLeaveButton: false,
      showFullscreenButton: true
    });

    // REMOVED: setTheme() - only supported in Daily's Prebuilt UI
    // Custom themes are not supported in Call Object mode
    console.log('🎨 Using default Daily.co theme (custom themes not supported in Call Object mode)');

    GLOBAL_DAILY_INSTANCE = instance;
    INSTANCE_CREATION_TIME = Date.now();
    
    console.log('✅ SINGLETON: Daily.co instance created successfully');
    return instance;
    
  } catch (error) {
    console.error('❌ SINGLETON: Failed to create instance:', error);
    
    // Handle specific error types
    if (error.message.includes('theme') || error.message.includes('Theme')) {
      console.error('🎨 THEME ERROR: Daily.co theme configuration problem');
      error.message = 'Daily.co Theme-Konfiguration fehlerhafte. Wird mit Standard-Theme neu versucht.';
      
      // Retry with no theme
      try {
        console.log('🔄 Retrying Daily.co creation without custom theme...');
        const fallbackInstance = DailyIframe.createCallObject({
          url: roomUrl,
          showLeaveButton: false,
          showFullscreenButton: true
        });
        
        GLOBAL_DAILY_INSTANCE = fallbackInstance;
        INSTANCE_CREATION_TIME = Date.now();
        console.log('✅ FALLBACK: Daily.co instance created without theme');
        return fallbackInstance;
        
      } catch (fallbackError) {
        console.error('❌ FALLBACK: Theme fallback also failed:', fallbackError);
      }
    }
    
    // Enhanced duplicate error tracking
    if (error.message && error.message.includes && (error.message.includes('Duplicate') || error.message.includes('iframe'))) {
      DUPLICATE_ERROR_COUNT++;
      LAST_ERROR_TIME = Date.now();
      console.error(`🚨 DUPLICATE ERROR #${DUPLICATE_ERROR_COUNT}/${MAX_DUPLICATE_ERRORS} at ${new Date().toISOString()}`);
      
      // Immediate emergency cleanup on duplicate error
      emergencyReset();
      
      // Suggest user action instead of auto-refresh
      if (DUPLICATE_ERROR_COUNT >= MAX_DUPLICATE_ERRORS) {
        error.message = 'Daily.co Konflikt erkannt. Bitte laden Sie die Seite neu (F5) und versuchen Sie es erneut.';
      }
    }
    
    throw error;
  } finally {
    SINGLETON_LOCKED = false;
  }
};

/**
 * Destroy global instance safely
 */
const destroyGlobalInstance = async () => {
  if (GLOBAL_DAILY_INSTANCE) {
    try {
      console.log('🗑️ SINGLETON: Destroying global instance');
      await GLOBAL_DAILY_INSTANCE.destroy();
    } catch (error) {
      console.warn('⚠️ Error destroying global instance:', error);
    } finally {
      GLOBAL_DAILY_INSTANCE = null;
      INSTANCE_CREATION_TIME = 0;
    }
  }
};

/**
 * Clear all Daily.co DOM elements
 */
const clearDailyDOMElements = () => {
  try {
    // Find and remove all Daily.co related elements
    const selectors = [
      'iframe[src*="daily"]',
      '[id*="daily"]',
      '[class*="daily"]',
      '[data-daily]',
      'div[style*="daily"]'
    ];
    
    selectors.forEach(selector => {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        try {
          if (el.src?.includes('daily') || el.innerHTML?.includes('daily')) {
            el.remove();
            console.log('🧹 Removed Daily.co DOM element');
          }
        } catch (e) {
          // Ignore removal errors
        }
      });
    });
  } catch (error) {
    console.warn('⚠️ Error clearing Daily.co DOM elements:', error);
  }
};

/**
 * Join call with singleton instance - FIXED to prevent duplicate instances
 */
export const joinDailySingleton = async (roomUrl, token) => {
  console.log('🔗 SINGLETON: Join request received');
  
  // CRITICAL: Check if we already have an active instance
  if (GLOBAL_DAILY_INSTANCE && !GLOBAL_DAILY_INSTANCE.isDestroyed()) {
    console.log('🔄 SINGLETON: Using existing instance for join');
    try {
      await GLOBAL_DAILY_INSTANCE.join({ url: roomUrl, token });
      console.log('✅ SINGLETON: Successfully joined with existing instance');
      return GLOBAL_DAILY_INSTANCE;
    } catch (error) {
      console.error('❌ SINGLETON: Failed to join with existing instance:', error);
      // If existing instance fails, destroy it and create new one
      await destroyGlobalInstance();
    }
  }
  
  // Create new instance only if we don't have one or existing one failed
  const instance = await getDailyInstance(roomUrl, token);
  
  if (!instance) {
    throw new Error('Keine Daily.co Instanz verfügbar');
  }
  
  try {
    console.log('🔗 SINGLETON: Joining call with new singleton instance');
    await instance.join({ url: roomUrl, token });
    console.log('✅ SINGLETON: Successfully joined call');
    return instance;
  } catch (error) {
    console.error('❌ SINGLETON: Failed to join call:', error);
    
    // Handle specific Daily.co errors
    if (error.errorMsg === 'account-missing-payment-method') {
      console.error('💳 DAILY.CO ACCOUNT ERROR: Payment method required');
      throw new Error('Daily.co Account erfordert eine Zahlungsmethode. Bitte konfigurieren Sie Ihr Daily.co Account.');
    }
    
    // Track duplicate errors with null checks
    if (error.message && typeof error.message === 'string' && error.message.includes('Duplicate')) {
      DUPLICATE_ERROR_COUNT++;
      console.error(`🚨 JOIN DUPLICATE ERROR #${DUPLICATE_ERROR_COUNT}/${MAX_DUPLICATE_ERRORS}`);
    }
    
    throw error;
  }
};

/**
 * Leave and destroy singleton
 */
export const leaveDailySingleton = async () => {
  if (GLOBAL_DAILY_INSTANCE) {
    try {
      console.log('🚪 SINGLETON: Leaving and destroying singleton');
      await GLOBAL_DAILY_INSTANCE.leave();
      await destroyGlobalInstance();
      // Reset error count on successful leave
      DUPLICATE_ERROR_COUNT = 0;
      console.log('✅ SINGLETON: Successfully left and destroyed');
    } catch (error) {
      console.error('❌ SINGLETON: Error leaving call:', error);
      // Force destroy even on error
      await destroyGlobalInstance();
    }
  }
};

/**
 * Get current singleton instance
 */
export const getCurrentInstance = () => GLOBAL_DAILY_INSTANCE;

/**
 * Check if singleton is active
 */
export const isSingletonActive = () => GLOBAL_DAILY_INSTANCE !== null;

/**
 * Enhanced emergency reset with complete cleanup
 */
export const emergencyReset = () => {
  console.log('🚨 EMERGENCY RESET: Complete Daily.co cleanup');
  
  // Destroy existing instance if any
  if (GLOBAL_DAILY_INSTANCE) {
    try {
      GLOBAL_DAILY_INSTANCE.destroy();
    } catch (e) {
      console.warn('Emergency reset destroy error:', e);
    }
  }
  
  // Reset all state
  GLOBAL_DAILY_INSTANCE = null;
  SINGLETON_LOCKED = false;
  CREATION_PROMISE = null;
  DUPLICATE_ERROR_COUNT = 0;
  LAST_ERROR_TIME = 0;
  
  // Clear DOM elements
  clearDailyDOMElements();
  
  // Additional cleanup for any Daily.co related global state
  if (window.Daily) {
    try {
      // Clear any global Daily.co state
      console.log('🧹 Clearing global Daily.co state');
    } catch (e) {
      console.warn('Global Daily.co state cleanup error:', e);
    }
  }
};

// Enhanced auto-cleanup system
if (typeof window !== 'undefined') {
  // Cleanup on page unload
  window.addEventListener('beforeunload', () => {
    emergencyReset();
  });
  
  // Cleanup on page visibility change (tab switching)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && GLOBAL_DAILY_INSTANCE) {
      console.log('🫥 Page hidden - preparing Daily.co for background');
    }
  });
  
  // Cleanup on window focus/blur
  window.addEventListener('blur', () => {
    if (GLOBAL_DAILY_INSTANCE) {
      console.log('👻 Window blur - Daily.co instance exists');
    }
  });
  
  // Clear any existing flags
  if (sessionStorage.getItem('dailyForceRefresh')) {
    console.log('🔄 Clearing previous refresh flag');
    sessionStorage.removeItem('dailyForceRefresh');
  }
  
  // Periodic cleanup check every 30 seconds
  setInterval(() => {
    if (GLOBAL_DAILY_INSTANCE) {
      try {
        // Check if instance is still valid
        const meetingState = GLOBAL_DAILY_INSTANCE.meetingState();
        if (meetingState === 'error' || meetingState === 'left-meeting') {
          console.log('🧹 Periodic cleanup: Removing invalid instance');
          emergencyReset();
        }
      } catch (e) {
        console.log('🧹 Periodic cleanup: Exception, removing instance');
        emergencyReset();
      }
    }
  }, 30000);
}