# Wallpaper Service

A lightweight standalone Windows app that sets the desktop wallpaper from any image URL. Designed to work with any website or application.

## Features

- 🖼️ Set wallpaper from any image URL
- 🌐 REST API for integration with websites
- 🧪 Built-in test page
- ⚡ Zero external dependencies (Python stdlib only)
- 🪶 Lightweight (~150 lines of code)

## Quick Start

### 1. Start the Service
```powershell
python wallpaper_service.py
```
Or double-click `run_wallpaper_service.bat`

### 2. Test It
Open `index.html` in your browser to test with the built-in UI.

## API Reference

### Set Wallpaper
```http
POST http://127.0.0.1:5050/set-wallpaper
Content-Type: application/json

{
    "image_url": "https://example.com/image.jpg"
}
```

**Response:**
```json
{ "success": true, "message": "Wallpaper set successfully" }
```

### Health Check
```http
GET http://127.0.0.1:5050/health
```

## Integration with Your Website

Add this JavaScript to your website:

```javascript
async function setAsWallpaper(imageUrl) {
    try {
        const response = await fetch('http://127.0.0.1:5050/set-wallpaper', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image_url: imageUrl })
        });
        
        if (response.ok) {
            alert('Wallpaper set!');
        } else {
            const data = await response.json();
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Wallpaper Service not running. Please start it first.');
    }
}
```

Then call it from a button:
```html
<button onclick="setAsWallpaper('https://example.com/photo.jpg')">
    Set as Wallpaper
</button>
```

## Auto-Start on Windows Boot (Optional)

1. Press `Win + R`, type `shell:startup`
2. Create a shortcut to `run_wallpaper_service.bat` in that folder

## Requirements

- Python 3.7+
- Windows OS
