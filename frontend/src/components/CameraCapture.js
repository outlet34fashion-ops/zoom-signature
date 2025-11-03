import React, { useState, useRef, useEffect } from 'react';

const CameraCapture = ({ isOpen, onClose, onCapture, mode = 'photo' }) => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [stream, setStream] = useState(null);
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [cameraStarted, setCameraStarted] = useState(false);
  const [manualStart, setManualStart] = useState(false);
  const [attemptedStart, setAttemptedStart] = useState(false);
  
  // Neue States für erweiterte Funktionen
  const [currentFacingMode, setCurrentFacingMode] = useState('environment'); // Standard: Rückkamera
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [recordedChunks, setRecordedChunks] = useState([]);

  // Erweiterte Kamera-Initialisierung mit expliziter Browser-Sicherheits-Erkennung
  const startCamera = async () => {
    console.log('🎥 Starting camera with enhanced browser security detection...');
    console.log('📍 Current URL:', window.location.href);
    console.log('🔒 Protocol:', window.location.protocol);
    console.log('🌐 Host:', window.location.hostname);
    console.log('🔐 Secure Context:', window.isSecureContext);
    console.log('🌍 User Agent:', navigator.userAgent);
    
    setIsLoading(true);
    setError('');
    
    // Kürzerer, aggressiver timeout für schnellere Fehlerbehandlung
    const globalTimeout = setTimeout(() => {
      console.log('⏰ CRITICAL: Camera access timeout - browser likely blocking access');
      setIsLoading(false);
      
      const isPreviewDomain = window.location.hostname.includes('preview.emergentagent.com');
      const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
      
      if (isPreviewDomain) {
        setError('🔒 BROWSER-SICHERHEITSRICHTLINIEN BLOCKIEREN KAMERA\n\n⚠️ BEKANNTES PROBLEM:\nModerne Browser blockieren Kamera-Zugriff auf Preview-Domains\n\n🔧 SOFORTLÖSUNG:\n\n1. 📱 HANDY-WORKAROUND:\n   • Verwenden Sie "Datei stattdessen wählen"\n   • Nehmen Sie Foto mit Kamera-App auf\n   • Wählen Sie es dann aus\n\n2. 💻 DESKTOP-WORKAROUND:\n   • Andere Kamera-Apps schließen (Zoom, Teams)\n   • Webcam ab- und wieder anstecken\n   • Browser komplett neu starten\n\n3. 🎯 GARANTIERTE LÖSUNG:\n   • Produktions-Domain verwenden\n   • Preview-Domains haben Sicherheitsbeschränkungen');
      } else {
        setError('⏱️ KAMERA ANTWORTET NICHT\n\n🔧 FEHLERDIAGNOSE:\n\n📱 MOBILE GERÄTE:\n• Browser-Berechtigung verweigert?\n• Andere Apps nutzen Kamera?\n• Kamera-Hardware defekt?\n\n💻 DESKTOP:\n• Webcam angeschlossen und funktionsfähig?\n• Andere Kamera-Apps geöffnet? (Zoom, Teams, Skype)\n• Windows-Kamera-Berechtigungen aktiviert?\n\n🔄 SOFORT-HILFE:\n• Browser komplett neu starten\n• Andere Kamera-Apps schließen\n• Webcam ab- und anstecken');
      }
    }, 3000); // Reduziert auf 3 Sekunden für schnellere Diagnose
    
    try {
      // Erweiterte Browser-Kompatibilitätsprüfung
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        clearTimeout(globalTimeout);
        throw new Error('Browser unterstützt keine Kamera');
      }

      // HTTPS-Sicherheitsprüfung
      if (!window.isSecureContext && window.location.hostname !== 'localhost') {
        clearTimeout(globalTimeout);
        throw new Error('HTTPS erforderlich');
      }

      // Explizite Berechtigungsprüfung VOR getUserMedia()
      try {
        const permissionResult = await navigator.permissions.query({name: 'camera'});
        console.log('📹 Camera permission status:', permissionResult.state);
        
        if (permissionResult.state === 'denied') {
          clearTimeout(globalTimeout);
          throw new Error('Camera permission explicitly denied');
        }
      } catch (permError) {
        console.log('⚠️ Permission API not supported or failed:', permError.message);
        // Weiter versuchen - nicht alle Browser unterstützen permissions.query
      }

      // Stoppe vorhandenen Stream
      if (stream) {
        console.log('🛑 Stopping existing stream...');
        stream.getTracks().forEach(track => track.stop());
        setStream(null);
      }

      // Aggressive Kamera-Zugriff mit expliziter Promise-Kontrolle
      console.log('🎥 Requesting camera access with explicit promise control...');
      
      let cameraStream = null;
      let lastError = null;
      
      // Verbesserte Browser-spezifische Konfigurationen
      const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
      const isSafari = /Safari/.test(navigator.userAgent) && !/Chrome/.test(navigator.userAgent);
      
      const configs = [
        // 1. Primäre Konfiguration mit gewählter Kamera (Standard: Frontkamera)
        { 
          video: { 
            facingMode: currentFacingMode,
            width: { ideal: 1280, max: 1920 },
            height: { ideal: 720, max: 1080 }
          }, 
          audio: true // Audio für Video-Aufnahme
        },
        
        // 2. Fallback ohne Audio
        { 
          video: { 
            facingMode: currentFacingMode,
            width: { ideal: 640, max: 1280 },
            height: { ideal: 480, max: 720 }
          }, 
          audio: false 
        },
        
        // 3. Safari-spezifisch mit aktueller Kamera
        ...(isSafari ? [
          { 
            video: { 
              facingMode: currentFacingMode,
              width: { ideal: 640 },
              height: { ideal: 480 }
            }, 
            audio: false 
          }
        ] : []),
        
        // 4. Basis-Konfiguration ohne facingMode (Fallback)
        { video: true, audio: false },
        
        // 5. Ultra-einfache Fallback-Konfiguration
        { 
          video: { 
            width: 320, 
            height: 240 
          }, 
          audio: false 
        }
      ];

      for (let i = 0; i < configs.length; i++) {
        const config = configs[i];
        console.log(`🎯 Trying config ${i + 1}/${configs.length}:`, config);
        
        try {
          // Sehr kurzer Timeout pro Versuch (1 Sekunde) für schnelle Diagnose
          const timeoutPromise = new Promise((_, reject) => 
            setTimeout(() => {
              console.log(`⏰ Config ${i + 1} timeout after 1 second`);
              reject(new Error(`Browser blocked camera access - config ${i + 1} timeout`));
            }, 1000)
          );
          
          console.log(`🎯 Attempting getUserMedia with config ${i + 1}:`, config);
          const streamPromise = navigator.mediaDevices.getUserMedia(config);
          
          // Explizite Promise-Überwachung
          streamPromise
            .then(stream => console.log(`✅ Config ${i + 1} - getUserMedia resolved with stream:`, stream.id))
            .catch(err => console.log(`❌ Config ${i + 1} - getUserMedia rejected:`, err.name, err.message));
          
          cameraStream = await Promise.race([streamPromise, timeoutPromise]);
          
          if (cameraStream && cameraStream.getVideoTracks().length > 0) {
            console.log(`✅ Camera access successful with config ${i + 1}! Stream ID:`, cameraStream.id);
            console.log(`📹 Video tracks:`, cameraStream.getVideoTracks().length);
            break;
          } else {
            throw new Error(`No video tracks in stream - config ${i + 1}`);
          }
          
        } catch (err) {
          console.log(`❌ Config ${i + 1} failed:`, err.name, err.message);
          lastError = err;
          
          // Sofort zur nächsten Konfiguration wechseln
          if (i < configs.length - 1) {
            await new Promise(resolve => setTimeout(resolve, 100)); // Nur 100ms Pause
          }
        }
      }

      if (!cameraStream) {
        throw lastError || new Error('Alle Kamera-Konfigurationen fehlgeschlagen');
      }

      console.log('✅ Camera stream obtained, setting up video...');
      clearTimeout(globalTimeout);
      setStream(cameraStream);

      // Warten auf Video-Element falls es noch nicht verfügbar ist
      console.log('📱 Setting up video element with stream...');
      console.log('🎯 Video element available:', !!videoRef.current);
      console.log('🎯 Camera stream available:', !!cameraStream);
      
      if (!cameraStream) {
        console.error('❌ No camera stream available');
        throw new Error('Kamera-Stream nicht verfügbar');
      }

      // Robuste Video-Element-Einrichtung mit Retry-Mechanismus
      const setupVideoElement = () => {
        return new Promise((resolve, reject) => {
          const maxAttempts = 10;
          let attempts = 0;
          
          const trySetup = () => {
            attempts++;
            console.log(`📹 Video setup attempt ${attempts}/${maxAttempts}`);
            
            if (videoRef.current && cameraStream) {
              try {
                videoRef.current.srcObject = cameraStream;
                
                const handleVideoReady = () => {
                  console.log('✅ Video metadata loaded, starting playback...');
                  
                  if (videoRef.current) {
                    videoRef.current.play()
                      .then(() => {
                        console.log('✅ Video playing successfully!');
                        setCameraStarted(true);
                        setIsLoading(false);
                        resolve();
                      })
                      .catch((playError) => {
                        console.error('❌ Video play failed:', playError);
                        reject(new Error('Video-Wiedergabe fehlgeschlagen'));
                      });
                  } else {
                    reject(new Error('Video-Element nach Setup nicht verfügbar'));
                  }
                };
                
                const handleVideoError = (event) => {
                  console.error('❌ Video error event:', event);
                  reject(new Error('Video-Stream-Fehler'));
                };
                
                // Event-Listener setzen
                videoRef.current.addEventListener('loadedmetadata', handleVideoReady, { once: true });
                videoRef.current.addEventListener('error', handleVideoError, { once: true });
                
                console.log('✅ Video element setup completed');
                
              } catch (setupError) {
                console.error('❌ Video setup error:', setupError);
                if (attempts < maxAttempts) {
                  console.log('🔄 Retrying video setup in 100ms...');
                  setTimeout(trySetup, 100);
                } else {
                  reject(new Error('Video-Element-Setup fehlgeschlagen nach mehreren Versuchen'));
                }
              }
            } else {
              console.log(`⏳ Video element or stream not ready yet (attempt ${attempts})`);
              console.log('   - Video element:', !!videoRef.current);
              console.log('   - Camera stream:', !!cameraStream);
              
              if (attempts < maxAttempts) {
                setTimeout(trySetup, 100);
              } else {
                reject(new Error('Video-Element oder Stream nach Wartezeit nicht verfügbar'));
              }
            }
          };
          
          trySetup();
        });
      };
      
      await setupVideoElement();

    } catch (err) {
      console.error('❌ Camera access failed:', err);
      clearTimeout(globalTimeout);
      setIsLoading(false);
      
      // Vereinfachte, benutzerfreundliche Fehlermeldungen
      let errorMessage = '';
      
      if (err.message.includes('Browser unterstützt keine Kamera')) {
        errorMessage = '❌ BROWSER-KOMPATIBILITÄT\n\n🔧 LÖSUNG:\n• Verwenden Sie Chrome, Firefox, Safari oder Edge\n• Aktualisieren Sie Ihren Browser auf die neueste Version';
      } 
      else if (err.message.includes('HTTPS erforderlich')) {
        errorMessage = '🔒 SICHERHEITSANFORDERUNG\n\n📱 ÖFFNEN SIE DIE APP ÜBER:\nhttps://liveshop-admin-1.preview.emergentagent.com\n\n✅ Akzeptieren Sie das SSL-Zertifikat\n✅ Erlauben Sie Kamera-Zugriff';
      }
      else if (err.name === 'NotAllowedError') {
        errorMessage = '🚫 KAMERA-ZUGRIFF BLOCKIERT\n\n🔧 SO LÖSEN SIE DAS:\n\n📱 MOBILE GERÄTE:\n• Tippen Sie "Erlauben" wenn der Browser nach Kamera-Zugriff fragt\n• Überprüfen Sie Browser-Einstellungen\n\n💻 DESKTOP:\n• Klicken Sie auf das Kamera-Symbol in der Adressleiste\n• Wählen Sie "Erlauben" für Kamera-Zugriff\n• Laden Sie die Seite neu';
      }
      else if (err.name === 'NotFoundError') {
        errorMessage = '📷 KEINE KAMERA GEFUNDEN\n\n🔍 PRÜFEN SIE:\n\n📱 SMARTPHONE:\n• Sind Kamera-Berechtigungen aktiviert?\n• Nutzt eine andere App bereits die Kamera?\n• Probieren Sie Vorder- und Rückkamera\n\n💻 COMPUTER:\n• Ist eine Webcam angeschlossen?\n• Wird sie von anderen Programmen verwendet?\n• Prüfen Sie die Geräte-Manager-Einstellungen';
      }
      else if (err.name === 'SecurityError' || err.name === 'NotReadableError') {
        errorMessage = '🔐 SICHERHEITSFEHLER\n\n🔧 LÖSUNGSSCHRITTE:\n\n1. Schließen Sie andere Apps die die Kamera nutzen:\n   • Zoom, Teams, Skype, etc.\n\n2. Browser neu starten\n\n3. Geräte-Neukonfiguration:\n   • Trennen Sie USB-Kameras kurz ab\n   • Smartphone: Flugmodus an/aus';
      }
      else if (err.message.includes('Timeout')) {
        errorMessage = '⏱️ KAMERA ANTWORTET NICHT\n\n🔄 VERSUCHEN SIE:\n\n1. Andere Kamera-Apps komplett schließen\n2. Browser komplett neu starten\n3. Seite neu laden (F5)\n4. Bei Android: Chrome-App-Cache leeren\n5. Bei iOS: Safari-Website-Daten löschen';
      }
      else {
        errorMessage = `🔧 KAMERA-FEHLER\n\n⚠️ Fehlertyp: ${err.name || 'Unbekannt'}\n📝 Details: ${err.message}\n\n🔄 LÖSUNGSVORSCHLÄGE:\n\n1. Browser komplett neu starten\n2. Andere Kamera-Apps schließen\n3. Seite neu laden (F5)\n4. Anderen Browser probieren\n\n💡 Falls das Problem bestehen bleibt:\n• Starten Sie Ihr Gerät neu\n• Probieren Sie es in einem anderen Browser`;
      }
      
      setError(errorMessage);
    }
  };

  // Foto aufnehmen - vereinfacht
  const takePhoto = () => {
    if (!videoRef.current || !canvasRef.current || !cameraStarted) {
      alert('❌ Kamera ist nicht bereit!');
      return;
    }

    console.log('📸 Taking photo...');
    
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');

    // Canvas-Größe an Video anpassen
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Foto aufnehmen
    ctx.drawImage(video, 0, 0);

    // Als Blob konvertieren
    canvas.toBlob(blob => {
      if (blob) {
        const file = new File([blob], `photo-${Date.now()}.jpg`, { type: 'image/jpeg' });
        console.log('✅ Photo captured:', file.size, 'bytes');
        onCapture(file);
        handleClose();
      } else {
        alert('❌ Foto-Erstellung fehlgeschlagen!');
      }
    }, 'image/jpeg', 0.9);
  };

  // Video-Aufnahme starten
  const startRecording = () => {
    if (!stream || isRecording) return;

    try {
      console.log('🎥 Starting video recording...');
      
      const options = {
        mimeType: 'video/webm;codecs=vp9' // Fallback zu vp8 falls nötig
      };
      
      // Fallback für andere Browser
      if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'video/webm;codecs=vp8';
      }
      if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'video/webm';
      }
      if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'video/mp4';
      }

      const recorder = new MediaRecorder(stream, options);
      const chunks = [];
      
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunks.push(event.data);
        }
      };
      
      recorder.onstop = () => {
        console.log('✅ Video recording stopped');
        const blob = new Blob(chunks, { type: recorder.mimeType });
        const file = new File([blob], 'video.webm', { type: recorder.mimeType });
        onCapture(file);
        handleClose();
      };
      
      recorder.onerror = (event) => {
        console.error('❌ Recording error:', event.error);
        setError('Fehler bei der Video-Aufnahme. Bitte versuchen Sie es erneut.');
        setIsRecording(false);
        setRecordingTime(0);
      };
      
      setMediaRecorder(recorder);
      setRecordedChunks(chunks);
      recorder.start();
      setIsRecording(true);
      setRecordingTime(0);
      
      // Start timer
      const timer = setInterval(() => {
        setRecordingTime(prev => {
          const newTime = prev + 1;
          if (newTime >= 30) { // Max 30 Sekunden
            stopRecording();
            clearInterval(timer);
          }
          return newTime;
        });
      }, 1000);
      
    } catch (error) {
      console.error('Error starting recording:', error);
      setError('Video-Aufnahme konnte nicht gestartet werden.');
    }
  };

  // Video-Aufnahme stoppen
  const stopRecording = () => {
    if (mediaRecorder && isRecording) {
      console.log('🛑 Stopping video recording...');
      mediaRecorder.stop();
      setIsRecording(false);
    }
  };
  // Kamera wechseln zwischen Front- und Rückkamera
  const switchCamera = async () => {
    if (!cameraStarted) return;
    
    try {
      console.log('🔄 Switching camera from', currentFacingMode, 'to', currentFacingMode === 'user' ? 'environment' : 'user');
      
      // Stop current stream
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
      
      // Stop recording if active
      if (isRecording && mediaRecorder) {
        mediaRecorder.stop();
        setIsRecording(false);
        setRecordingTime(0);
      }
      
      // Switch facing mode
      const newFacingMode = currentFacingMode === 'user' ? 'environment' : 'user';
      setCurrentFacingMode(newFacingMode);
      
      // Reset states
      setCameraStarted(false);
      setStream(null);
      setIsLoading(true);
      
      // Small delay then restart camera with new facing mode
      setTimeout(() => {
        startCamera();
      }, 200);
      
    } catch (error) {
      console.error('Error switching camera:', error);
      setError('Fehler beim Wechseln der Kamera. Bitte versuchen Sie es erneut.');
    }
  };

  const handleClose = () => {
    // Stop any recording
    if (isRecording && mediaRecorder) {
      mediaRecorder.stop();
    }
    
    // Clear long press timer
    if (window.longPressTimer) {
      clearTimeout(window.longPressTimer);
      window.longPressTimer = null;
    }
    
    // Stop camera stream
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
    
    // Reset all states
    setCameraStarted(false);
    setIsLoading(false);
    setError('');
    setManualStart(false);
    setAttemptedStart(false);
    setIsRecording(false);
    setRecordingTime(0);
    setMediaRecorder(null);
    setRecordedChunks([]);
    
    onClose();
  };

  // Kamera automatisch starten bei Öffnen
  useEffect(() => {
    if (isOpen && !cameraStarted && !isLoading && !error) {
      console.log('🎥 Auto-starting camera for mode:', mode);
      setManualStart(true);
      startCamera();
    }
    
    return () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
    };
  }, [isOpen]);

  // Auto-start video recording nach Kamera-Start
  useEffect(() => {
    if (mode === 'video' && cameraStarted && !isRecording && !error) {
      console.log('🎥 Auto-starting video recording...');
      setTimeout(() => {
        startRecording();
      }, 1000);
    }
  }, [cameraStarted, mode]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-90 p-2">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-sm mx-2 overflow-hidden max-h-screen">
        
        {/* Kompakter Header */}
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-4 py-3 flex justify-between items-center">
          <h2 className="text-lg font-bold">📸 Kamera</h2>
          <button 
            onClick={handleClose}
            className="text-white hover:text-gray-300 text-xl font-bold bg-red-500 hover:bg-red-600 w-8 h-8 rounded-full flex items-center justify-center transition-all"
          >
            ✕
          </button>
        </div>

        {/* Kompakter Kamera-Bereich */}
        <div className="relative bg-black" style={{ height: '280px' }}>
          
          {/* Auto-Start Meldung */}
          {!cameraStarted && !error && isLoading && (
            <div className="absolute inset-0 flex items-center justify-center text-white">
              <div className="text-center p-4">
                <div className="text-6xl mb-4">📷</div>
                <p className="text-lg">
                  {mode === 'video' ? '🎥 Video-Kamera startet...' : '📸 Kamera startet...'}
                </p>
                <div className="mt-4">
                  <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
                </div>
              </div>
            </div>
          )}
          
          {/* Loading State */}
          {isLoading && (
            <div className="absolute inset-0 flex items-center justify-center text-white">
              <div className="text-center">
                <div className="text-6xl mb-4">📷</div>
                <p className="text-lg">Kamera wird gestartet...</p>
                <div className="mt-4">
                  <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
                </div>
                <p className="text-sm text-gray-400 mt-4">
                  ⏳ Falls das zu lange dauert, versuchen Sie es erneut
                </p>
              </div>
            </div>
          )}

          {/* Error State */}
          {error && (
            <div className="absolute inset-0 flex items-center justify-center text-center p-4 overflow-y-auto">
              <div className="max-w-md">
                <div className="text-4xl text-red-500 mb-4">⚠️</div>
                <div className="text-red-600 font-medium mb-4 text-xs leading-5 whitespace-pre-line">
                  {error}
                </div>
                <div className="flex flex-col space-y-2">
                  <button
                    onClick={() => {
                      setError('');
                      setCameraStarted(false);
                      setIsLoading(false);
                      setManualStart(true);
                      setAttemptedStart(false);
                    }}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm"
                  >
                    🔄 Erneut versuchen
                  </button>
                  <button
                    onClick={() => {
                      // Detaillierte Anleitung basierend auf Browser und Gerät
                      const userAgent = navigator.userAgent;
                      const isMobile = /iPhone|iPad|iPod|Android/i.test(userAgent);
                      const isChrome = userAgent.includes('Chrome');
                      const isFirefox = userAgent.includes('Firefox');
                      const isSafari = userAgent.includes('Safari') && !isChrome;
                      
                      let guide = '📱 KAMERA-BERECHTIGUNGEN AKTIVIEREN\n\n';
                      
                      if (isMobile) {
                        if (isSafari) {
                          guide += '🍎 SAFARI (iPhone/iPad):\n1. Einstellungen → Safari → Kamera\n2. Wählen Sie "Fragen" oder "Erlauben"\n3. Laden Sie die Website neu\n\n';
                        } else if (isChrome) {
                          guide += '📱 CHROME (Android):\n1. Tippen Sie auf das Schloss-Symbol in der Adressleiste\n2. Tippen Sie auf "Berechtigungen"\n3. Aktivieren Sie "Kamera"\n\n';
                        }
                        guide += '🔄 ALLGEMEIN:\n• Schließen Sie andere Kamera-Apps\n• Starten Sie den Browser neu\n• Prüfen Sie System-Kamera-Berechtigungen';
                      } else {
                        if (isChrome) {
                          guide += '💻 CHROME (Desktop):\n1. Klicken Sie auf das Schloss-Symbol 🔒\n2. Wählen Sie "Kamera" → "Erlauben"\n3. Laden Sie die Seite neu\n\n';
                        } else if (isFirefox) {
                          guide += '🦊 FIREFOX:\n1. Klicken Sie auf das Kamera-Symbol\n2. Wählen Sie "Erlauben und merken"\n3. Falls nötig: about:preferences#privacy\n\n';
                        }
                        guide += '🔧 PROBLEMLÖSUNG:\n• Schließen Sie Zoom, Teams, Skype\n• Andere Browser-Tabs mit Kamera schließen\n• Webcam ab- und anstecken';
                      }
                      
                      alert(guide);
                    }}
                    className="bg-orange-600 hover:bg-orange-700 text-white px-4 py-2 rounded-lg text-sm"
                  >
                    📋 Schritt-für-Schritt Anleitung
                  </button>
                  <button
                    onClick={() => {
                      // Verbesserte Fallback: Mobile Kamera-Zugriff
                      const input = document.createElement('input');
                      input.type = 'file';
                      input.accept = 'image/*';
                      
                      // Mobile-spezifische Kamera-Aktivierung
                      const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
                      if (isMobile) {
                        input.capture = 'environment'; // Versuche Hauptkamera
                      }
                      
                      input.onchange = (e) => {
                        const file = e.target.files[0];
                        if (file) {
                          console.log('✅ File selected via mobile camera fallback:', file.name, file.size, 'bytes');
                          onCapture(file);
                          handleClose();
                        }
                      };
                      
                      input.click();
                      console.log('📱 Mobile camera fallback activated');
                    }}
                    className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg text-sm font-semibold"
                  >
                    📱 Handy-Kamera verwenden
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Video Feed - Always present for proper ref setup */}
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="w-full h-full object-cover"
            style={{ 
              display: (!error && !isLoading && cameraStarted) ? 'block' : 'none',
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0
            }}
          />
        </div>

        {/* Kompakte Controls für Smartphone */}
        {cameraStarted && !error && (
          <div className="bg-gray-100 px-3 py-3">
            
            {!isRecording ? (
              <div className="flex flex-col space-y-2">
                {/* Obere Reihe: Video und Foto Buttons */}
                <div className="flex space-x-2">
                  <button
                    onClick={startRecording}
                    className="flex-1 bg-red-600 hover:bg-red-700 text-white py-3 rounded-lg font-semibold flex items-center justify-center space-x-2 shadow-md transition-all"
                  >
                    <span className="text-xl">🎥</span>
                    <span className="text-sm">Video</span>
                  </button>
                  
                  <button
                    onClick={takePhoto}
                    className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold flex items-center justify-center space-x-2 shadow-md transition-all"
                  >
                    <span className="text-xl">📸</span>
                    <span className="text-sm">Foto</span>
                  </button>
                </div>
                
                {/* Untere Reihe: Kamera wechseln und Schließen */}
                <div className="flex space-x-2">
                  <button
                    onClick={switchCamera}
                    className="flex-1 bg-gray-600 hover:bg-gray-700 text-white py-2 rounded-lg flex items-center justify-center space-x-2 transition-all"
                    title={`Zur ${currentFacingMode === 'user' ? 'Rück' : 'Front'}kamera wechseln`}
                  >
                    <span className="text-base">
                      {currentFacingMode === 'user' ? '🤳' : '📷'}
                    </span>
                    <span className="text-xs">
                      {currentFacingMode === 'user' ? 'Selfie' : 'Rück'}
                    </span>
                  </button>
                  
                  <button
                    onClick={handleClose}
                    className="flex-1 bg-red-500 hover:bg-red-600 text-white py-2 rounded-lg flex items-center justify-center space-x-2 transition-all"
                    title="Schließen"
                  >
                    <span className="text-base">✕</span>
                    <span className="text-xs">Schließen</span>
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex flex-col space-y-2">
                {/* Recording Status */}
                <div className="bg-red-100 border border-red-300 rounded-lg p-2 text-center">
                  <p className="text-red-700 font-semibold text-sm">
                    🔴 AUFNAHME • {recordingTime}s / 30s
                  </p>
                </div>
                
                {/* Stop Button */}
                <button
                  onClick={stopRecording}
                  className="w-full bg-red-800 hover:bg-red-900 text-white py-3 rounded-lg font-semibold flex items-center justify-center space-x-2 shadow-lg animate-pulse transition-all"
                >
                  <span className="text-xl">⏹️</span>
                  <span>Stoppen ({recordingTime}s)</span>
                </button>
              </div>
            )}
          </div>
        )}

        {/* Hidden Canvas */}
        <canvas ref={canvasRef} style={{ display: 'none' }} />
      </div>
    </div>
  );
};

export default CameraCapture;