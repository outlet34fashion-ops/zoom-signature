import React from 'react';

const MediaUploadModal = ({ isOpen, onClose, onCameraSelect, onVideoSelect, onFileSelect }) => {
  if (!isOpen) return null;

  const handleCameraSelect = () => {
    console.log('📷 Camera photo option selected');
    onCameraSelect('photo');
    onClose();
  };

  const handleVideoSelect = () => {
    console.log('🎥 Camera video option selected');
    onVideoSelect ? onVideoSelect() : onCameraSelect('video');
    onClose();
  };

  const handleFileSelect = () => {
    console.log('📁 File selection option selected'); 
    onFileSelect();
    onClose();
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 animate-fadeIn" style={{zIndex: 9999}}>
      <div className="bg-white rounded-xl shadow-2xl max-w-md w-full animate-slideUp">
        {/* Header */}
        <div className="px-4 py-3 border-b border-gray-200">
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-bold text-gray-800">
              📸 Fotos & Videos
            </h3>
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700 text-xl font-bold w-7 h-7 flex items-center justify-center transition-colors duration-100"
            >
              ×
            </button>
          </div>
        </div>

        {/* Direkte Buttons - Video links, Kamera rechts */}
        <div className="p-4">
          <div className="grid grid-cols-2 gap-3 mb-4">
            
            {/* Video Button - Links */}
            <button
              onClick={handleVideoSelect}
              className="flex flex-col items-center p-4 border-2 border-red-200 bg-red-50 rounded-lg hover:border-red-400 hover:bg-red-100 transition-all duration-200 group active:scale-95"
            >
              <div className="text-4xl mb-2">🎥</div>
              <h4 className="text-sm font-semibold text-red-700 group-hover:text-red-800 text-center">
                Video
              </h4>
              <p className="text-xs text-red-600 text-center mt-1">
                Aufnahme starten
              </p>
            </button>

            {/* Kamera Button - Rechts */}
            <button
              onClick={handleCameraSelect}
              className="flex flex-col items-center p-4 border-2 border-blue-200 bg-blue-50 rounded-lg hover:border-blue-400 hover:bg-blue-100 transition-all duration-200 group active:scale-95"
            >
              <div className="text-4xl mb-2">📷</div>
              <h4 className="text-sm font-semibold text-blue-700 group-hover:text-blue-800 text-center">
                Foto
              </h4>
              <p className="text-xs text-blue-600 text-center mt-1">
                Sofort aufnehmen
              </p>
            </button>
          </div>

          {/* File Upload Option - Unten */}
          <button
            onClick={handleFileSelect}
            className="w-full flex items-center space-x-3 p-3 border-2 border-gray-200 rounded-lg hover:border-gray-400 hover:bg-gray-50 transition-all duration-200 group active:scale-95"
          >
            <div className="text-3xl">📁</div>
            <div className="text-left flex-1">
              <h4 className="text-sm font-semibold text-gray-800 group-hover:text-gray-900">
                Datei auswählen
              </h4>
              <p className="text-xs text-gray-600">
                Vorhandene Bilder/Videos hochladen
              </p>
            </div>
            <div className="text-gray-400 group-hover:text-gray-600 text-lg">→</div>
          </button>
        </div>

        {/* Instructions */}
        <div className="px-4 pb-3 border-t border-gray-100">
          <div className="mt-2 text-center">
            <p className="text-xs text-gray-500">
              📷 Rückkamera als Standard • 💡 Direkte Aufnahme
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MediaUploadModal;