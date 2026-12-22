# 🚀 Mobile App: Step-by-Step Backend Connection Guide

Follow these 7 steps to connect your React Native (Mobile) application to the Multivendor project backend correctly.

---

## 📍 Step 1: Determine Your Backend URL
Mobile emulators and real devices cannot use `localhost` because it refers to the device itself, not your computer. Use the correct IP address:

| Testing Method | URL to use in Mobile Code |
| :--- | :--- |
| **Android Emulator** | `http://10.0.2.2/api/` |
| **iOS Simulator** | `http://localhost/api/` |
| **Physical Device (Real Phone)** | `http://YOUR_COMPUTER_IP/api/` |

---

## 📦 Step 2: Install Required Libraries
Open your mobile project terminal and run:
```bash
npm install axios @react-native-async-storage/async-storage
```

---

## 🔧 Step 3: Create the Central API Client
Create a file `src/api/client.ts`. This client handles the automatic injection of **Guest IDs** and **JWT Tokens**.

```typescript
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const apiClient = axios.create({
  baseURL: 'http://10.0.2.2/api/', // Change this based on Step 1
  headers: { 'Content-Type': 'application/json' }
});

// Interceptor to add Identity & Auth headers
apiClient.interceptors.request.use(async (config) => {
  const guestId = await AsyncStorage.getItem('guest_id');
  const token = await AsyncStorage.getItem('access_token');
  
  if (guestId) config.headers['X-Guest-Id'] = guestId;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  
  return config;
});

export default apiClient;
```

---

## 🔑 Step 4: Implement Authentication (Login)
Create `src/api/auth.ts` to handle user login and token persistence.

```typescript
import apiClient from './client';
import AsyncStorage from '@react-native-async-storage/async-storage';

export const loginUser = async (email, password) => {
  const res = await apiClient.post('token/', { email, password });
  // Store tokens for future use
  await AsyncStorage.setItem('access_token', res.data.access);
  await AsyncStorage.setItem('refresh_token', res.data.refresh);
  return res.data;
};
```

---

## 🛍️ Step 5: Fetch the Product Feed
Create `src/api/products.ts` to connect your Home Screen to the backend catalog.

```typescript
import apiClient from './client';

export const getProducts = async () => {
  const response = await apiClient.get('products/');
  return response.data; // List of items from the Django backend
};
```

---

## 🛒 Step 6: Initialize the Guest Identity
In your `App.ts` or main entry point, ensure a unique `guest_id` is created on first launch. This tracks the user's cart before they log in.

```typescript
import AsyncStorage from '@react-native-async-storage/async-storage';

const ensureGuestId = async () => {
  const existingId = await AsyncStorage.getItem('guest_id');
  if (!existingId) {
    const newId = 'guest_' + Math.random().toString(36).substr(2, 9);
    await AsyncStorage.setItem('guest_id', newId);
  }
};
```

---

## 🛰️ Step 7: Verify the Connection
1.  **Back-end**: Ensure your Docker containers are running (`docker-compose up`).
2.  **Mobile**: Start your app and trigger a product fetch.
3.  **Check Logs**: Look at your Backend terminal. You should see a log like:
    `web-1 | "GET /api/products/ HTTP/1.1" 200`
