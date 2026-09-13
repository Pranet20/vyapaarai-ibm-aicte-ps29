/**
 * Enhanced Vernacular Voice Engine for VyapaarAI
 * Supports Speech-to-Text (STT) and Text-to-Speech (TTS) with Play/Pause/Stop
 * across 11 official Indian languages.
 */

class VoiceEngine {
  constructor() {
    this.isRecording = false;
    this.isSpeaking = false;
    this.isPaused = false;
    this.recognition = null;
    this.speechSynthesis = window.speechSynthesis || null;
    this.currentUtterance = null;
    this.speechRate = 0.95;
    this.initRecognition();
  }

  initRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      this.recognition = new SpeechRecognition();
      this.recognition.continuous = false;
      this.recognition.interimResults = true;
      this.recognition.maxAlternatives = 1;
    }
  }

  getLanguageCode(lang) {
    const mapping = {
      "en": "en-IN",
      "hi": "hi-IN",
      "mr": "mr-IN",
      "ta": "ta-IN",
      "te": "te-IN",
      "bn": "bn-IN",
      "gu": "gu-IN",
      "kn": "kn-IN",
      "ml": "ml-IN",
      "pa": "pa-IN",
      "or": "or-IN"
    };
    return mapping[lang] || "hi-IN";
  }

  startListening(lang, onResult, onStart, onEnd, onError) {
    if (!this.recognition) {
      if (onError) onError("Voice recognition not supported in this browser. Please type your inquiry.");
      return;
    }

    // Stop speaking if currently speaking
    this.stopSpeaking();

    this.recognition.lang = this.getLanguageCode(lang);

    this.recognition.onstart = () => {
      this.isRecording = true;
      if (onStart) onStart();
    };

    this.recognition.onresult = (event) => {
      let transcript = "";
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        transcript += event.results[i][0].transcript;
      }
      if (onResult) onResult(transcript, event.results[0].isFinal);
    };

    this.recognition.onerror = (event) => {
      this.isRecording = false;
      if (onError) onError(event.error);
    };

    this.recognition.onend = () => {
      this.isRecording = false;
      if (onEnd) onEnd();
    };

    try {
      this.recognition.start();
    } catch (e) {
      console.warn("Recognition start error:", e);
      if (onError) onError(e.message);
    }
  }

  stopListening() {
    if (this.recognition && this.isRecording) {
      try {
        this.recognition.stop();
      } catch (e) {}
      this.isRecording = false;
    }
  }

  speak(text, lang = "hi", onStart, onEnd) {
    if (!this.speechSynthesis) return;

    this.stopSpeaking();

    // Clean markdown and formatting symbols for natural spoken flow
    let cleanText = text
      .replace(/###/g, "")
      .replace(/##/g, "")
      .replace(/#/g, "")
      .replace(/\*\*/g, "")
      .replace(/\*/g, "")
      .replace(/`/g, "")
      .replace(/\[.*?\]\(.*?\)/g, "")
      .replace(/[-•_~]/g, " ")
      .replace(/\s+/g, " ")
      .trim();

    if (!cleanText) return;

    this.currentUtterance = new SpeechSynthesisUtterance(cleanText);
    const langCode = this.getLanguageCode(lang);
    this.currentUtterance.lang = langCode;
    this.currentUtterance.rate = this.speechRate;
    this.currentUtterance.pitch = 1.0;

    // Try finding matching native voice if available in browser
    const voices = this.speechSynthesis.getVoices();
    const matchedVoice = voices.find(v => v.lang === langCode || v.lang.startsWith(langCode.slice(0, 2)));
    if (matchedVoice) {
      this.currentUtterance.voice = matchedVoice;
    }

    this.currentUtterance.onstart = () => {
      this.isSpeaking = true;
      this.isPaused = false;
      if (onStart) onStart();
    };

    this.currentUtterance.onend = () => {
      this.isSpeaking = false;
      this.isPaused = false;
      if (onEnd) onEnd();
    };

    this.currentUtterance.onerror = () => {
      this.isSpeaking = false;
      this.isPaused = false;
      if (onEnd) onEnd();
    };

    this.speechSynthesis.speak(this.currentUtterance);
  }

  pauseSpeaking() {
    if (this.speechSynthesis && this.isSpeaking && !this.isPaused) {
      this.speechSynthesis.pause();
      this.isPaused = true;
    }
  }

  resumeSpeaking() {
    if (this.speechSynthesis && this.isPaused) {
      this.speechSynthesis.resume();
      this.isPaused = false;
    }
  }

  stopSpeaking() {
    if (this.speechSynthesis) {
      this.speechSynthesis.cancel();
      this.isSpeaking = false;
      this.isPaused = false;
    }
  }

  setRate(rate) {
    this.speechRate = rate;
    if (this.currentUtterance) {
      this.currentUtterance.rate = rate;
    }
  }
}

window.voiceEngine = new VoiceEngine();
