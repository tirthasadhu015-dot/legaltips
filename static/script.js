const appConfig = window.NYAYAAI_CONFIG || {};
const currentLanguage = appConfig.language || "en";

const uiText = {
  en: {
    labels: {
      description: "Description",
      purpose: "Purpose",
      context: "Context",
      penalty: "Penalty",
      source: "Source",
      specialization: "Specialization",
      location: "Location",
      parser: "Parser",
      lawyerId: "Lawyer ID",
      phone: "Phone",
      address: "Address",
      detectedType: "Detected Legal Document Type",
      confidence: "Confidence",
      summary: "Layman's Summary",
      extractionNotes: "Extraction Notes",
      howToFix: "How To Fix This",
      obligations: "Key Obligations",
      rights: "Rights and Benefits",
      risks: "Risks and Exposure",
      preview: "Extracted Preview"
    },
    msg: {
      enterSearch: "Enter a section number, article, Act name, or legal keyword.",
      searchingLaws: "Searching legal provisions...",
      noLawResults: "No direct match found in the legal dataset.",
      lawResults: (count) => `${count} matching provision(s) found.`,
      searchFailed: "Search failed. Run the project with Flask or keep data/laws.json accessible in Live Server.",
      enterLawyerQuery: "Enter a natural-language lawyer query first.",
      searchingLawyers: "Searching the lawyer directory...",
      noLawyers: "No lawyers matched the extracted location and specialization yet.",
      lawyerResults: (count) => `${count} lawyer profile(s) found.`,
      lawyerSearchFailed: "Lawyer search could not reach the backend. Run `python app.py` and open http://127.0.0.1:5000.",
      enterChat: "Please describe your legal situation first.",
      analyzingChat: "Analyzing your query...",
      chatFailed: "Legal summary failed. Run the project with Flask or keep data/laws.json accessible in Live Server.",
      choosePdf: "Choose a PDF file first.",
      onlyPdf: "Only PDF files are supported.",
      pdfTooLarge: "PDF is too large. Upload a file up to 16 MB.",
      analyzingPdf: "Reading and summarizing the document...",
      backendPdf: "PDF upload needs the Flask backend. Run `python app.py` and open http://127.0.0.1:5000.",
      unexpectedServer: "The server returned an unexpected response. Open the app from Flask at http://127.0.0.1:5000 and try again.",
      analysisReady: (name, mode) => `Analysis ready for ${name || "the uploaded PDF"} using ${mode} extraction.`,
      pdfBackendFailed: "The PDF request could not reach the backend. Run `python app.py` and open http://127.0.0.1:5000.",
      pdfRenderFailed: (message) => `The document was processed, but the page could not display the result cleanly: ${message}`,
      noPdfSelected: "No PDF selected yet.",
      selectedPdf: (name) => `Selected: ${name}`,
      pdfSelectedReady: "PDF selected. Click Analyze Document to upload it.",
      noObligations: "No obligations extracted.",
      noRights: "No rights extracted.",
      noRisks: "No major risks extracted.",
      previewUnavailable: "Preview unavailable.",
      unclearDoc: "Unclear legal document",
      low: "Low",
      medium: "Medium",
      high: "High"
    }
  },
  bn: {
    labels: {
      description: "বিবরণ",
      purpose: "উদ্দেশ্য",
      context: "প্রসঙ্গ",
      penalty: "শাস্তি",
      source: "উৎস",
      specialization: "বিশেষজ্ঞতা",
      location: "অবস্থান",
      parser: "পার্সার",
      lawyerId: "Lawyer ID",
      phone: "ফোন",
      address: "ঠিকানা",
      detectedType: "শনাক্ত আইনি ডকুমেন্টের ধরন",
      confidence: "বিশ্বাসযোগ্যতা",
      summary: "সহজ ভাষার সারাংশ",
      extractionNotes: "এক্সট্র্যাকশন নোট",
      howToFix: "এটি কীভাবে ঠিক করবেন",
      obligations: "মূল দায়বদ্ধতা",
      rights: "অধিকার ও সুবিধা",
      risks: "ঝুঁকি ও এক্সপোজার",
      preview: "এক্সট্র্যাক্টেড প্রিভিউ"
    },
    msg: {
      enterSearch: "একটি ধারা নম্বর, অনুচ্ছেদ, আইন বা কীওয়ার্ড লিখুন।",
      searchingLaws: "আইনি বিধান খোঁজা হচ্ছে...",
      noLawResults: "আইনি ডেটাসেটে সরাসরি কোনো মিল পাওয়া যায়নি।",
      lawResults: (count) => `${count}টি মিল পাওয়া বিধান পাওয়া গেছে।`,
      searchFailed: "সার্চ ব্যর্থ হয়েছে। Flask দিয়ে প্রজেক্ট চালান বা `data/laws.json` অ্যাক্সেসযোগ্য রাখুন।",
      enterLawyerQuery: "প্রথমে স্বাভাবিক ভাষায় আইনজীবী অনুসন্ধান লিখুন।",
      searchingLawyers: "আইনজীবী ডিরেক্টরি খোঁজা হচ্ছে...",
      noLawyers: "নির্বাচিত অবস্থান ও বিশেষজ্ঞতায় এখনও কোনো আইনজীবী মেলেনি।",
      lawyerResults: (count) => `${count}টি আইনজীবী প্রোফাইল পাওয়া গেছে।`,
      lawyerSearchFailed: "ব্যাকএন্ডে আইনজীবী অনুসন্ধান পৌঁছাতে পারেনি। `python app.py` চালিয়ে `http://127.0.0.1:5000` খুলুন।",
      enterChat: "প্রথমে আপনার আইনি পরিস্থিতি লিখুন।",
      analyzingChat: "আপনার প্রশ্ন বিশ্লেষণ করা হচ্ছে...",
      chatFailed: "আইনি সারাংশ তৈরি হয়নি। Flask দিয়ে প্রজেক্ট চালান বা `data/laws.json` অ্যাক্সেসযোগ্য রাখুন।",
      choosePdf: "প্রথমে একটি PDF বেছে নিন।",
      onlyPdf: "শুধুমাত্র PDF ফাইল সমর্থিত।",
      pdfTooLarge: "PDF অনেক বড়। 16 MB পর্যন্ত ফাইল আপলোড করুন।",
      analyzingPdf: "ডকুমেন্ট পড়া ও সারাংশ তৈরি হচ্ছে...",
      backendPdf: "PDF আপলোডের জন্য Flask ব্যাকএন্ড দরকার। `python app.py` চালিয়ে `http://127.0.0.1:5000` খুলুন।",
      unexpectedServer: "সার্ভার অপ্রত্যাশিত রেসপন্স দিয়েছে। Flask থেকে অ্যাপ খুলে আবার চেষ্টা করুন।",
      analysisReady: (name, mode) => `${name || "আপলোড করা PDF"}-এর বিশ্লেষণ ${mode} এক্সট্র্যাকশন দিয়ে প্রস্তুত।`,
      pdfBackendFailed: "PDF অনুরোধ ব্যাকএন্ডে পৌঁছাতে পারেনি। `python app.py` চালিয়ে `http://127.0.0.1:5000` খুলুন।",
      pdfRenderFailed: (message) => `ডকুমেন্ট প্রসেস হয়েছে, কিন্তু ফলাফল দেখাতে সমস্যা হয়েছে: ${message}`,
      noPdfSelected: "এখনও কোনো PDF নির্বাচিত হয়নি।",
      selectedPdf: (name) => `নির্বাচিত: ${name}`,
      pdfSelectedReady: "PDF নির্বাচিত হয়েছে। আপলোড করতে ডকুমেন্ট বিশ্লেষণ করুন বোতামে ক্লিক করুন।",
      noObligations: "কোনো দায়বদ্ধতা বের করা যায়নি।",
      noRights: "কোনো অধিকার বের করা যায়নি।",
      noRisks: "কোনো বড় ঝুঁকি বের করা যায়নি।",
      previewUnavailable: "প্রিভিউ উপলব্ধ নয়।",
      unclearDoc: "অস্পষ্ট আইনি ডকুমেন্ট",
      low: "নিম্ন",
      medium: "মাঝারি",
      high: "উচ্চ"
    }
  },
  hi: {
    labels: {
      description: "विवरण",
      purpose: "उद्देश्य",
      context: "संदर्भ",
      penalty: "दंड",
      source: "स्रोत",
      specialization: "विशेषज्ञता",
      location: "स्थान",
      parser: "पार्सर",
      lawyerId: "Lawyer ID",
      phone: "फ़ोन",
      address: "पता",
      detectedType: "पहचाना गया कानूनी दस्तावेज़ प्रकार",
      confidence: "विश्वसनीयता",
      summary: "सरल भाषा सारांश",
      extractionNotes: "एक्सट्रैक्शन नोट्स",
      howToFix: "इसे कैसे ठीक करें",
      obligations: "मुख्य दायित्व",
      rights: "अधिकार और लाभ",
      risks: "जोखिम और प्रभाव",
      preview: "एक्सट्रैक्टेड प्रीव्यू"
    },
    msg: {
      enterSearch: "धारा संख्या, अनुच्छेद, अधिनियम या कानूनी कीवर्ड दर्ज करें।",
      searchingLaws: "कानूनी प्रावधान खोजे जा रहे हैं...",
      noLawResults: "कानूनी डेटासेट में कोई सीधा मिलान नहीं मिला।",
      lawResults: (count) => `${count} मिलान करने वाले प्रावधान मिले।`,
      searchFailed: "खोज विफल रही। Flask के साथ प्रोजेक्ट चलाएं या `data/laws.json` को उपलब्ध रखें।",
      enterLawyerQuery: "पहले स्वाभाविक भाषा में वकील खोज लिखें।",
      searchingLawyers: "वकील निर्देशिका खोजी जा रही है...",
      noLawyers: "निकाले गए स्थान और विशेषज्ञता से अभी कोई वकील मेल नहीं खाया।",
      lawyerResults: (count) => `${count} वकील प्रोफ़ाइल मिलीं।`,
      lawyerSearchFailed: "वकील खोज बैकएंड तक नहीं पहुंच सकी। `python app.py` चलाकर `http://127.0.0.1:5000` खोलें।",
      enterChat: "पहले अपनी कानूनी स्थिति लिखें।",
      analyzingChat: "आपके प्रश्न का विश्लेषण किया जा रहा है...",
      chatFailed: "कानूनी सारांश विफल रहा। Flask के साथ प्रोजेक्ट चलाएं या `data/laws.json` को उपलब्ध रखें।",
      choosePdf: "पहले एक PDF चुनें।",
      onlyPdf: "केवल PDF फ़ाइलें समर्थित हैं।",
      pdfTooLarge: "PDF बहुत बड़ी है। 16 MB तक की फ़ाइल अपलोड करें।",
      analyzingPdf: "दस्तावेज़ पढ़ा और सारांशित किया जा रहा है...",
      backendPdf: "PDF अपलोड के लिए Flask बैकएंड चाहिए। `python app.py` चलाकर `http://127.0.0.1:5000` खोलें।",
      unexpectedServer: "सर्वर ने अप्रत्याशित उत्तर दिया। Flask से ऐप खोलकर फिर प्रयास करें।",
      analysisReady: (name, mode) => `${name || "अपलोड की गई PDF"} के लिए ${mode} एक्सट्रैक्शन के साथ विश्लेषण तैयार है।`,
      pdfBackendFailed: "PDF अनुरोध बैकएंड तक नहीं पहुंच सका। `python app.py` चलाकर `http://127.0.0.1:5000` खोलें।",
      pdfRenderFailed: (message) => `दस्तावेज़ संसाधित हुआ, लेकिन परिणाम सही ढंग से दिखाया नहीं जा सका: ${message}`,
      noPdfSelected: "अभी तक कोई PDF चयनित नहीं है।",
      selectedPdf: (name) => `चयनित: ${name}`,
      pdfSelectedReady: "PDF चयनित है। अपलोड करने के लिए दस्तावेज़ विश्लेषण करें पर क्लिक करें।",
      noObligations: "कोई दायित्व नहीं निकाला गया।",
      noRights: "कोई अधिकार नहीं निकाला गया।",
      noRisks: "कोई बड़ा जोखिम नहीं निकाला गया।",
      previewUnavailable: "प्रीव्यू उपलब्ध नहीं है।",
      unclearDoc: "अस्पष्ट कानूनी दस्तावेज़",
      low: "निम्न",
      medium: "मध्यम",
      high: "उच्च"
    }
  }
};

function textGroup() {
  return uiText[currentLanguage] || uiText.en;
}

function t(path, ...args) {
  const [group, key] = path.split(".");
  const value = textGroup()?.[group]?.[key] ?? uiText.en?.[group]?.[key] ?? path;
  return typeof value === "function" ? value(...args) : value;
}

const voiceMessages = {
  en: {
    voiceUnsupported: "Voice input is not supported in this browser. Try a recent Chrome, Edge, or Safari build.",
    voiceIdle: "Tap the microphone and speak your legal query.",
    voiceListening: "Listening...",
    voiceProcessing: "Processing your voice input...",
    voiceNoSpeech: "No clear speech was detected. Please try again.",
    voiceDenied: "Microphone permission was denied. Please allow microphone access and try again.",
    voiceError: "Voice input could not be completed right now."
  },
  bn: {
    voiceUnsupported: "এই ব্রাউজারে ভয়েস ইনপুট সমর্থিত নয়। সাম্প্রতিক Chrome, Edge বা Safari ব্যবহার করুন।",
    voiceIdle: "মাইক্রোফোনে ট্যাপ করে আপনার আইনি প্রশ্ন বলুন।",
    voiceListening: "শুনছে...",
    voiceProcessing: "আপনার ভয়েস ইনপুট প্রসেস করা হচ্ছে...",
    voiceNoSpeech: "পরিষ্কার ভয়েস ধরা পড়েনি। আবার চেষ্টা করুন।",
    voiceDenied: "মাইক্রোফোন অনুমতি দেওয়া হয়নি। অনুমতি দিয়ে আবার চেষ্টা করুন।",
    voiceError: "এখন ভয়েস ইনপুট সম্পন্ন করা যাচ্ছে না।"
  },
  hi: {
    voiceUnsupported: "इस ब्राउज़र में वॉइस इनपुट समर्थित नहीं है। हाल की Chrome, Edge या Safari बिल्ड आज़माएँ।",
    voiceIdle: "माइक्रोफ़ोन दबाकर अपना कानूनी प्रश्न बोलिए।",
    voiceListening: "सुन रहा है...",
    voiceProcessing: "आपके वॉइस इनपुट को प्रोसेस किया जा रहा है...",
    voiceNoSpeech: "स्पष्ट आवाज़ नहीं मिली। कृपया फिर से कोशिश करें।",
    voiceDenied: "माइक्रोफ़ोन अनुमति अस्वीकृत हो गई। कृपया एक्सेस दें और फिर से कोशिश करें।",
    voiceError: "अभी वॉइस इनपुट पूरा नहीं हो सका।"
  }
};

Object.entries(voiceMessages).forEach(([language, messages]) => {
  uiText[language] = uiText[language] || {};
  uiText[language].msg = { ...(uiText[language].msg || {}), ...messages };
});

const searchInput = document.getElementById("searchInput");
const searchButton = document.getElementById("searchButton");
const searchStatus = document.getElementById("searchStatus");
const searchResults = document.getElementById("searchResults");
const lawyerSearchInput = document.getElementById("lawyerSearchInput");
const lawyerSearchButton = document.getElementById("lawyerSearchButton");
const lawyerSearchStatus = document.getElementById("lawyerSearchStatus");
const lawyerSearchMeta = document.getElementById("lawyerSearchMeta");
const lawyerSearchResults = document.getElementById("lawyerSearchResults");
const lawyerVoiceButton = document.getElementById("lawyerVoiceButton");
const lawyerVoiceStatus = document.getElementById("lawyerVoiceStatus");
const chatInput = document.getElementById("chatInput");
const chatButton = document.getElementById("chatButton");
const chatResponse = document.getElementById("chatResponse");
const chatMatches = document.getElementById("chatMatches");
const chatVoiceButton = document.getElementById("chatVoiceButton");
const chatVoiceStatus = document.getElementById("chatVoiceStatus");
const pdfInput = document.getElementById("pdfInput");
const pdfSelected = document.getElementById("pdfSelected");
const analyzeButton = document.getElementById("analyzeButton");
const analyzeStatus = document.getElementById("analyzeStatus");
const analyzeResponse = document.getElementById("analyzeResponse");

let localLawCache = null;
const maxUploadSizeBytes = 16 * 1024 * 1024;
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition || null;
const speechLocales = {
  en: "en-IN",
  bn: "bn-IN",
  hi: "hi-IN"
};
let activeVoiceSession = null;

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function normalizeText(value) {
  return (value || "").toLowerCase().replace(/\s+/g, " ").trim();
}

function label(name) {
  return t(`labels.${name}`);
}

function confidenceLabel(value) {
  const key = String(value || "low").toLowerCase();
  return t(`msg.${key}`);
}

function getSpeechLocale(language) {
  return speechLocales[language] || speechLocales.en;
}

function setVoiceState(button, statusNode, message = "", isListening = false) {
  if (button) {
    button.classList.toggle("is-listening", isListening);
    button.setAttribute("aria-pressed", isListening ? "true" : "false");
  }
  if (statusNode) {
    statusNode.textContent = message;
    statusNode.classList.toggle("is-listening", isListening);
  }
}

function focusAndMoveCaretToEnd(field) {
  if (!field) return;
  field.focus();
  if (typeof field.selectionStart === "number" && typeof field.selectionEnd === "number") {
    const end = field.value.length;
    field.selectionStart = end;
    field.selectionEnd = end;
  }
}

function buildVoiceController({ button, statusNode, field, onCommit }) {
  if (!button || !statusNode || !field) return null;

  if (!SpeechRecognition) {
    button.disabled = true;
    setVoiceState(button, statusNode, t("msg.voiceUnsupported"));
    return null;
  }

  setVoiceState(button, statusNode, t("msg.voiceIdle"));

  return {
    button,
    statusNode,
    field,
    recognition: null,
    finalTranscript: "",
    baseValue: "",
    stop() {
      if (this.recognition) {
        this.recognition.onend = null;
        this.recognition.stop();
        this.recognition = null;
      }
      activeVoiceSession = null;
      setVoiceState(this.button, this.statusNode, t("msg.voiceIdle"));
    },
    start() {
      if (activeVoiceSession && activeVoiceSession !== this) {
        activeVoiceSession.stop();
      }

      const recognition = new SpeechRecognition();
      this.recognition = recognition;
      this.finalTranscript = "";
      this.baseValue = field.value.trim();
      recognition.lang = getSpeechLocale(currentLanguage);
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.maxAlternatives = 1;

      recognition.onstart = () => {
        activeVoiceSession = this;
        setVoiceState(this.button, this.statusNode, t("msg.voiceListening"), true);
      };

      recognition.onresult = (event) => {
        let interimTranscript = "";
        for (let index = event.resultIndex; index < event.results.length; index += 1) {
          const transcript = event.results[index][0]?.transcript || "";
          if (event.results[index].isFinal) {
            this.finalTranscript = `${this.finalTranscript} ${transcript}`.trim();
          } else {
            interimTranscript = `${interimTranscript} ${transcript}`.trim();
          }
        }

        const liveTranscript = `${this.finalTranscript} ${interimTranscript}`.trim();
        field.value = [this.baseValue, liveTranscript].filter(Boolean).join(" ").trim();
        focusAndMoveCaretToEnd(field);
      };

      recognition.onerror = (event) => {
        const errorType = String(event.error || "").toLowerCase();
        let message = t("msg.voiceError");
        if (errorType === "not-allowed" || errorType === "service-not-allowed") {
          message = t("msg.voiceDenied");
        } else if (errorType === "no-speech" || errorType === "audio-capture") {
          message = t("msg.voiceNoSpeech");
        }
        setVoiceState(this.button, this.statusNode, message);
        activeVoiceSession = null;
      };

      recognition.onend = () => {
        const transcript = this.finalTranscript.trim();
        this.recognition = null;

        if (transcript) {
          setVoiceState(this.button, this.statusNode, t("msg.voiceProcessing"));
          Promise.resolve(onCommit())
            .catch(() => {})
            .finally(() => {
              if (activeVoiceSession === this) activeVoiceSession = null;
              setVoiceState(this.button, this.statusNode, t("msg.voiceIdle"));
            });
          return;
        }

        if (activeVoiceSession === this) activeVoiceSession = null;
        if (statusNode.textContent === t("msg.voiceListening")) {
          setVoiceState(this.button, this.statusNode, t("msg.voiceNoSpeech"));
        }
      };

      recognition.start();
    },
    toggle() {
      if (activeVoiceSession === this) {
        this.stop();
        return;
      }
      this.start();
    }
  };
}

function lawCard(law) {
  return `
    <article class="result-card">
      <div class="law-meta">
        <span class="pill">${escapeHtml(law.code)}</span>
        <span class="pill">${escapeHtml(law.section)}</span>
      </div>
      <h3>${escapeHtml(law.title)}</h3>
      <p><strong>${label("description")}:</strong> ${escapeHtml(law.description)}</p>
      <p><strong>${label("purpose")}:</strong> ${escapeHtml(law.purpose)}</p>
      <p><strong>${label("context")}:</strong> ${escapeHtml(law.context)}</p>
      <p><strong>${label("penalty")}:</strong> ${escapeHtml(law.penalty)}</p>
      ${
        law.source_url
          ? `<p><strong>${label("source")}:</strong> <a href="${encodeURI(law.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(
              law.source_name || "Open source text"
            )}</a></p>`
          : ""
      }
    </article>
  `;
}

function lawyerCard(lawyer) {
  return `
    <article class="result-card">
      <div class="law-meta">
        <span class="pill">${escapeHtml(lawyer.specialization)}</span>
        <span class="pill">${escapeHtml(lawyer.location)}</span>
      </div>
      <h3>${escapeHtml(lawyer.name)}</h3>
      <p><strong>${label("lawyerId")}:</strong> ${escapeHtml(lawyer.lawyer_id)}</p>
      <p><strong>${label("phone")}:</strong> ${escapeHtml(lawyer.phone)}</p>
      <p><strong>${label("address")}:</strong> ${escapeHtml(lawyer.address)}</p>
    </article>
  `;
}

function searchLocalLaws(query, laws) {
  const normalizedQuery = normalizeText(query);
  if (!normalizedQuery) return [];

  const queryTokens = normalizedQuery.split(" ");
  const scored = laws
    .map((law) => {
      const section = normalizeText(law.section);
      const code = normalizeText(law.code);
      const title = normalizeText(law.title);
      const haystack = normalizeText(
        [law.code, law.section, law.title, law.description, law.purpose, law.context, law.penalty, law.keywords].join(" ")
      );

      if (!(haystack.includes(normalizedQuery) || queryTokens.every((token) => haystack.includes(token)))) {
        return null;
      }

      let score = 0;
      if (normalizedQuery === section) score += 120;
      if (normalizedQuery === `${code} ${section}`.trim()) score += 110;
      if (section.startsWith(normalizedQuery)) score += 80;
      if (title.includes(normalizedQuery)) score += 40;
      if (haystack.includes(normalizedQuery)) score += 20;
      score += queryTokens.filter((token) => haystack.includes(token)).length * 5;
      return { score, law };
    })
    .filter(Boolean)
    .sort((a, b) => b.score - a.score || a.law.section.localeCompare(b.law.section));

  return scored.map((entry) => entry.law);
}

async function loadLocalLaws() {
  if (localLawCache) return localLawCache;

  for (const path of ["../data/laws.json", "/data/laws.json", "./data/laws.json"]) {
    try {
      const response = await fetch(path);
      if (response.ok) {
        localLawCache = await response.json();
        return localLawCache;
      }
    } catch (_error) {
      continue;
    }
  }

  throw new Error("Local law dataset could not be loaded.");
}

async function readJsonSafely(response) {
  const raw = await response.text();
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch (_error) {
    return null;
  }
}

async function handleSearch() {
  const query = searchInput.value.trim();
  searchResults.innerHTML = "";

  if (!query) {
    searchStatus.textContent = t("msg.enterSearch");
    return;
  }

  searchStatus.textContent = t("msg.searchingLaws");
  try {
    const response = await fetch(`/api/search?query=${encodeURIComponent(query)}&lang=${encodeURIComponent(currentLanguage)}`);
    if (response.ok) {
      const data = await response.json();
      if (!data.results.length) {
        searchStatus.textContent = t("msg.noLawResults");
        return;
      }

      searchStatus.textContent = t("msg.lawResults", data.count);
      searchResults.innerHTML = data.results.map(lawCard).join("");
      return;
    }
  } catch (_error) {}

  try {
    const laws = await loadLocalLaws();
    const results = searchLocalLaws(query, laws).slice(0, 10);
    if (!results.length) {
      searchStatus.textContent = t("msg.noLawResults");
      return;
    }

    searchStatus.textContent = t("msg.lawResults", results.length);
    searchResults.innerHTML = results.map(lawCard).join("");
  } catch (_error) {
    searchStatus.textContent = t("msg.searchFailed");
  }
}

function renderLawyerSearchMeta(parsed) {
  if (!lawyerSearchMeta) return;

  const chips = [];
  if (parsed?.specialization) {
    chips.push(`<span class="status-chip">${label("specialization")}: ${escapeHtml(parsed.specialization)}</span>`);
  }
  if (parsed?.location) {
    chips.push(`<span class="status-chip">${label("location")}: ${escapeHtml(parsed.location)}</span>`);
  }
  if (parsed?.source) {
    chips.push(`<span class="status-chip">${label("parser")}: ${escapeHtml(String(parsed.source).toUpperCase())}</span>`);
  }
  lawyerSearchMeta.innerHTML = chips.join("");
}

async function handleLawyerSearch() {
  const query = lawyerSearchInput.value.trim();
  lawyerSearchResults.innerHTML = "";
  if (lawyerSearchMeta) lawyerSearchMeta.innerHTML = "";

  if (!query) {
    lawyerSearchStatus.textContent = t("msg.enterLawyerQuery");
    return;
  }

  lawyerSearchStatus.textContent = t("msg.searchingLawyers");
  try {
    const response = await fetch(`/api/lawyer-search?query=${encodeURIComponent(query)}&lang=${encodeURIComponent(currentLanguage)}`);
    const data = await readJsonSafely(response);
    if (!response.ok) {
      lawyerSearchStatus.textContent = data?.error || t("msg.lawyerSearchFailed");
      return;
    }

    renderLawyerSearchMeta(data?.parsed);
    if (!data?.results?.length) {
      lawyerSearchStatus.textContent = t("msg.noLawyers");
      return;
    }

    lawyerSearchStatus.textContent = t("msg.lawyerResults", data.count);
    lawyerSearchResults.innerHTML = data.results.map(lawyerCard).join("");
  } catch (_error) {
    lawyerSearchStatus.textContent = t("msg.lawyerSearchFailed");
  }
}

function containsAny(text, terms) {
  return terms.some((term) => text.includes(term));
}

function assessLegalIssue(message) {
  const text = normalizeText(message);
  const rules = [
    {
      name: "Cheating or fraud",
      match: ["cheat", "fraud", "deceive", "scam", "fake job", "took money", "ponzi", "forged promise"],
      outcome: "Potentially criminal issue",
      sectionRefs: ["IPC Section 415", "IPC Section 420", "BNS Section 318"],
      penalties: "Cheating-related offences can involve imprisonment and fine depending on dishonest intention and loss caused.",
      explanation: "The facts suggest deception, inducement, or dishonest gain.",
      nextSteps: [
        "Preserve payment proof, chats, emails, receipts, and bank details.",
        "Prepare a timeline showing what was promised and what actually happened.",
        "If money or property was taken by deception, a police complaint may be considered."
      ]
    }
  ];

  const matched = rules
    .map((rule) => ({ ...rule, matchCount: rule.match.filter((term) => text.includes(term)).length }))
    .filter((rule) => rule.matchCount > 0)
    .sort((left, right) => right.matchCount - left.matchCount || left.name.localeCompare(right.name));

  if (matched.length) return matched.slice(0, 3);

  return [
    {
      name: "General legal review",
      outcome: "Needs more facts",
      sectionRefs: ["Exact provision depends on the detailed facts"],
      penalties: "A reliable legal summary needs the exact act, intent, timing, place, and available evidence.",
      explanation: "The current description is too broad to safely label as legal, illegal, civil, or criminal.",
      nextSteps: [
        "State what happened, who did it, when it happened, and what proof you have.",
        "Mention whether there was money loss, injury, threat, document signing, or police involvement.",
        "Include names of any notices, agreements, or official documents if relevant."
      ]
    }
  ];
}

function buildSolutionSteps(message, matchedRules) {
  const text = normalizeText(message);
  const steps = [];

  if (["urgent", "immediate", "now", "today", "danger", "unsafe"].some((term) => text.includes(term))) {
    steps.push("If there is immediate danger, contact local police, emergency support, or a trusted lawyer without delay.");
  }

  matchedRules.forEach((rule) => {
    rule.nextSteps.forEach((step) => {
      if (!steps.includes(step)) steps.push(step);
    });
  });

  if (["money", "payment", "transfer", "bank", "upi", "salary"].some((term) => text.includes(term))) {
    steps.push("Keep transaction records in one place, including bank entries, UPI IDs, invoices, and screenshots.");
  }

  if (message.trim().split(/\s+/).length < 12) {
    steps.push("Add more facts such as what happened, when it happened, who was involved, and what proof you already have.");
  }

  return steps.slice(0, 5);
}

function renderLawMatches(laws) {
  if (!laws?.length) {
    chatMatches.innerHTML = "";
    return;
  }

  chatMatches.innerHTML = laws
    .map(
      (law) => `
        <div class="result-card">
          <div class="law-meta">
            <span class="pill">${escapeHtml(law.code)}</span>
            <span class="pill">${escapeHtml(law.section)}</span>
          </div>
          <strong>${escapeHtml(law.title)}</strong>
          <p>${escapeHtml(law.description)}</p>
        </div>
      `
    )
    .join("");
}

function buildLocalChatResponse(message, laws) {
  const matchedRules = assessLegalIssue(message);
  const matchedLaws = searchLocalLaws(message, laws).slice(0, 5);
  const dominant = matchedRules[0];
  const refs = [];

  matchedRules.forEach((rule) => {
    rule.sectionRefs.forEach((ref) => {
      if (!refs.includes(ref)) refs.push(ref);
    });
  });

  matchedLaws.forEach((law) => {
    const ref = `${law.code} ${law.section}`.trim();
    if (!refs.includes(ref)) refs.push(ref);
  });

  const nextSteps = buildSolutionSteps(message, matchedRules);
  return {
    answer:
      `Preliminary view: ${matchedRules.map((rule) => rule.outcome).join(", ")}\n\n` +
      `Possible issue type: ${matchedRules.map((rule) => rule.name).join(", ")}\n\n` +
      `Why this may apply: ${dominant.explanation}\n\n` +
      `Relevant provisions to review: ${refs.slice(0, 8).join(", ")}\n\n` +
      `Possible legal consequence: ${dominant.penalties}\n\n` +
      "Practical solution for this message:\n" +
      nextSteps.slice(0, 4).map((step) => `- ${step}`).join("\n"),
    matchedLaws
  };
}

async function handleChat(options = {}) {
  const message = chatInput.value.trim();
  if (!message) {
    chatResponse.textContent = t("msg.enterChat");
    return;
  }

  chatResponse.textContent = t("msg.analyzingChat");
  chatResponse.classList.remove("empty-state");
  chatMatches.innerHTML = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language: currentLanguage, prefer_gemini: Boolean(options.preferGemini) })
    });

    if (response.ok) {
      const data = await response.json();
      chatResponse.textContent = data.answer;
      renderLawMatches(data.matched_laws);
      return;
    }
  } catch (_error) {}

  try {
    const laws = await loadLocalLaws();
    const localResponse = buildLocalChatResponse(message, laws);
    chatResponse.textContent = localResponse.answer;
    renderLawMatches(localResponse.matchedLaws);
  } catch (_error) {
    chatResponse.textContent = t("msg.chatFailed");
  }
}

function renderList(items) {
  const normalizedItems = Array.isArray(items) ? items : items == null ? [] : [items];
  return `<ul class="clean-list">${normalizedItems.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

async function handleAnalyze() {
  const file = pdfInput.files[0];
  analyzeResponse.innerHTML = "";

  if (!file) {
    analyzeStatus.textContent = t("msg.choosePdf");
    return;
  }
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    analyzeStatus.textContent = t("msg.onlyPdf");
    return;
  }
  if (file.size > maxUploadSizeBytes) {
    analyzeStatus.textContent = t("msg.pdfTooLarge");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);
  formData.append("language", currentLanguage);

  analyzeStatus.textContent = t("msg.analyzingPdf");
  analyzeButton.disabled = true;

  try {
    const response = await fetch("/api/analyze", { method: "POST", body: formData });
    const data = await readJsonSafely(response);

    if (!response.ok) {
      if (response.status === 404) {
        analyzeStatus.textContent = t("msg.backendPdf");
        return;
      }
      const details = data?.details?.length ? ` ${data.details.join(" | ")}` : "";
      analyzeStatus.textContent = `${data?.error || t("msg.backendPdf")}${details}`;
      return;
    }

    if (!data) {
      analyzeStatus.textContent = t("msg.unexpectedServer");
      return;
    }

    const extractionMode = String(data.extraction_mode || "unknown").toUpperCase();
    analyzeStatus.textContent = t("msg.analysisReady", data.filename, extractionMode);
    analyzeResponse.innerHTML = `
      <section class="analysis-panel full">
        <h3>${label("detectedType")}</h3>
        <p><strong>${escapeHtml(data.document_type || t("msg.unclearDoc"))}</strong></p>
        <p><strong>${label("confidence")}:</strong> ${escapeHtml(confidenceLabel(data.document_confidence))}</p>
        <p>${escapeHtml(data.document_reason || t("msg.unclearDoc"))}</p>
        ${data.document_clues?.length ? `<p><strong>Clues:</strong> ${escapeHtml(data.document_clues.join(", "))}</p>` : ""}
      </section>
      <section class="analysis-panel full">
        <h3>${label("summary")}</h3>
        <p>${escapeHtml(data.summary)}</p>
      </section>
      ${
        data.extraction_issues?.length
          ? `<section class="analysis-panel full"><h3>${label("extractionNotes")}</h3>${renderList(data.extraction_issues)}</section>`
          : ""
      }
      ${
        data.resolution_steps?.length
          ? `<section class="analysis-panel full"><h3>${label("howToFix")}</h3>${renderList(data.resolution_steps)}</section>`
          : ""
      }
      <section class="analysis-panel">
        <h3>${label("obligations")}</h3>
        ${renderList(data.obligations || [t("msg.noObligations")])}
      </section>
      <section class="analysis-panel">
        <h3>${label("rights")}</h3>
        ${renderList(data.rights || [t("msg.noRights")])}
      </section>
      <section class="analysis-panel full">
        <h3>${label("risks")}</h3>
        ${renderList(data.risks || [t("msg.noRisks")])}
      </section>
      <section class="analysis-panel full">
        <h3>${label("preview")}</h3>
        <p>${escapeHtml(data.extracted_preview || t("msg.previewUnavailable"))}</p>
      </section>
    `;
  } catch (error) {
    analyzeStatus.textContent =
      error instanceof TypeError ? t("msg.pdfBackendFailed") : t("msg.pdfRenderFailed", error.message);
  } finally {
    analyzeButton.disabled = false;
  }
}

function handlePdfSelection() {
  const file = pdfInput.files[0];
  analyzeResponse.innerHTML = "";

  if (!file) {
    pdfSelected.textContent = t("msg.noPdfSelected");
    analyzeStatus.textContent = "";
    return;
  }

  pdfSelected.textContent = t("msg.selectedPdf", file.name);
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    analyzeStatus.textContent = t("msg.onlyPdf");
    return;
  }
  if (file.size > maxUploadSizeBytes) {
    analyzeStatus.textContent = t("msg.pdfTooLarge");
    return;
  }

  analyzeStatus.textContent = t("msg.pdfSelectedReady");
}

if (searchButton && searchInput) {
  searchButton.addEventListener("click", handleSearch);
  searchInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") handleSearch();
  });
}

if (lawyerSearchButton && lawyerSearchInput) {
  lawyerSearchButton.addEventListener("click", handleLawyerSearch);
  lawyerSearchInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") handleLawyerSearch();
  });
}

if (chatButton) {
  chatButton.addEventListener("click", handleChat);
}

if (pdfInput) {
  pdfInput.addEventListener("change", handlePdfSelection);
}

if (analyzeButton) {
  analyzeButton.addEventListener("click", handleAnalyze);
}

const lawyerVoiceController = buildVoiceController({
  button: lawyerVoiceButton,
  statusNode: lawyerVoiceStatus,
  field: lawyerSearchInput,
  onCommit: handleLawyerSearch
});

const chatVoiceController = buildVoiceController({
  button: chatVoiceButton,
  statusNode: chatVoiceStatus,
  field: chatInput,
  onCommit: () => handleChat({ preferGemini: true })
});

if (lawyerVoiceButton && lawyerVoiceController) {
  lawyerVoiceButton.addEventListener("click", () => lawyerVoiceController.toggle());
}

if (chatVoiceButton && chatVoiceController) {
  chatVoiceButton.addEventListener("click", () => chatVoiceController.toggle());
}
