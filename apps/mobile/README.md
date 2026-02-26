# WoundWatch Mobile App

React Native mobile application for patients to track wound healing progress.

## Features

- 📸 Guided photo capture with quality checks
- 📅 Daily check-in with symptoms tracking
- 📊 Healing timeline visualization
- 🔔 AI-powered risk assessment feedback
- 📱 Offline support (coming soon)
- 🎨 Beautiful, intuitive UI

## Setup

### Prerequisites

- Node.js 18+
- Expo CLI: `npm install -g expo-cli`
- iOS Simulator (Mac) or Android Emulator

### Installation

```bash
cd apps/mobile
npm install
```

### Running

```bash
# Start Expo development server
npm start

# Run on iOS
npm run ios

# Run on Android
npm run android
```

## Configuration

Update the API URL in `src/context/AuthContext.js`:

```javascript
const API_URL = 'http://your-api-url:8000';
```

For physical devices, use your computer's IP address instead of `localhost`.

## Project Structure

```
mobile/
├── App.js                 # Main app component
├── src/
│   ├── screens/          # Screen components
│   │   ├── LoginScreen.js
│   │   ├── HomeScreen.js
│   │   ├── CheckInScreen.js
│   │   ├── TimelineScreen.js
│   │   └── ProfileScreen.js
│   └── context/          # React context
│       └── AuthContext.js
└── assets/               # Images and icons
```

## Building for Production

### iOS

```bash
expo build:ios
```

### Android

```bash
expo build:android
```

## Notes

- Camera permissions are required for photo capture
- Ensure API URL is accessible from your device/emulator
- For production, configure proper API endpoints and authentication
