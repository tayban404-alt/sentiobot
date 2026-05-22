import { initializeApp, getApps } from "firebase/app";

import {
  initializeAuth,
  getReactNativePersistence,
} from "firebase/auth";

import AsyncStorage from "@react-native-async-storage/async-storage";

import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "AIzaSyCo7_d76oJErwvB15litF9TwuGslLMv-m0",
  authDomain: "sentiobot-d4b6c.firebaseapp.com",
  projectId: "sentiobot-d4b6c",
  storageBucket: "sentiobot-d4b6c.firebasestorage.app",
  messagingSenderId: "760260121351",
  appId: "1:760260121351:web:0c1607fa246abd5cbf2ba2"
};
const app = getApps().length === 0
  ? initializeApp(firebaseConfig)
  : getApps()[0];

export const auth = initializeAuth(app, {
  persistence: getReactNativePersistence(AsyncStorage),
});

export const db = getFirestore(app);