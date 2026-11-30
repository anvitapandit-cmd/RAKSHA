/* Raksha: interface language (English / Hindi / Marathi). Loaded last.
   Swaps every piece of interface text by exact-match lookup, including text the app adds later.
   The choice also sets the microphone, spoken replies, Assistant, Public view and Situation report language.
   Please have a Marathi and a Hindi speaker read the translations once before you submit. */
(() => {
  // "English": [Hindi, Marathi]
  const D = {
    "Home": ["होम", "मुख्यपृष्ठ"], "Report": ["रिपोर्ट", "अहवाल"], "Public View": ["सार्वजनिक दृश्य", "सार्वजनिक दृश्य"], "Control Room": ["कंट्रोल रूम", "नियंत्रण कक्ष"],
    "Assistant": ["सहायक", "सहाय्यक"], "Situation Report": ["स्थिति रिपोर्ट", "परिस्थिती अहवाल"],
    "Disaster Intelligence & Response Assistant": ["आपदा सूचना और प्रतिक्रिया सहायक", "आपत्ती माहिती व प्रतिसाद सहाय्यक"],
    "connecting…": ["जुड़ रहा है…", "जोडत आहे…"], "Sarvam AI connected": ["Sarvam AI जुड़ा है", "Sarvam AI जोडले आहे"],
    "Offline mode · add SARVAM_API_KEY for voice": ["ऑफ़लाइन मोड", "ऑफलाइन मोड"], "Backend not reachable": ["सर्वर उपलब्ध नहीं", "सर्व्हर उपलब्ध नाही"],
    "Raksha": ["रक्षा", "रक्षा"],
    // home
    "Voice-first emergency reporting": ["आवाज़ से आपातकालीन रिपोर्ट", "आवाजाने आपत्कालीन अहवाल"],
    "Say what is happening.": ["बताइए, क्या हो रहा है।", "काय होत आहे ते सांगा."], "does the rest.": ["बाकी सब संभालता है।", "बाकी सर्व सांभाळतो."],
    "Speak in Marathi, Hindi or English. Raksha asks for anything that is missing, turns it into a clear, prioritised report for the control room, and answers back in your language.":
      ["मराठी, हिन्दी या अंग्रेज़ी में बोलिए। जो जानकारी छूटी हो, रक्षा पूछता है, फिर उसे कंट्रोल रूम के लिए साफ़, प्राथमिकता वाली रिपोर्ट बना देता है और आपकी भाषा में जवाब देता है।",
       "मराठी, हिंदी किंवा इंग्रजीत बोला. काही माहिती राहिली असेल तर रक्षा विचारतो, मग ती नियंत्रण कक्षासाठी स्पष्ट, प्राधान्यक्रमाचा अहवाल बनवतो आणि तुमच्या भाषेत उत्तर देतो."],
    "Report an emergency": ["आपातकाल की रिपोर्ट करें", "आपत्कालीन घटनेची नोंद करा"], "See the live picture": ["लाइव स्थिति देखें", "थेट परिस्थिती पहा"],
    "In immediate danger, call": ["तुरंत खतरे में हों तो पहले", "तात्काळ धोक्यात असल्यास आधी"], "first.": ["पर कॉल करें।", "वर कॉल करा."],
    "· Karve Road": ["· कर्वे रोड", "· कर्वे रोड"], "Flood": ["बाढ़", "पूर"], "Priority": ["प्राथमिकता", "प्राधान्य"], "Marathi · Hindi · English": ["मराठी · हिन्दी · अंग्रेज़ी", "मराठी · हिंदी · इंग्रजी"],
    "languages, spoken or typed": ["भाषाएँ, बोलकर या लिखकर", "भाषा, बोलून किंवा लिहून"], "API keys needed to run": ["चलाने के लिए API कुंजी", "चालवण्यासाठी API की"],
    "of reports start unverified": ["रिपोर्ट शुरू में असत्यापित", "अहवाल सुरुवातीला असत्यापित"], "human decides, always": ["निर्णय हमेशा इंसान का", "निर्णय नेहमी माणसाचा"],
    "How it works": ["यह कैसे काम करता है", "हे कसे चालते"], "Speak": ["बोलिए", "बोला"], "Raksha asks": ["रक्षा पूछता है", "रक्षा विचारतो"], "Control room sees": ["कंट्रोल रूम देखता है", "नियंत्रण कक्ष पाहतो"],
    "Tap the microphone and describe the emergency in your own language. No forms to fill in.": ["माइक दबाइए और अपनी भाषा में बताइए। कोई फ़ॉर्म नहीं।", "माइक दाबा आणि तुमच्या भाषेत सांगा. फॉर्म भरायचा नाही."],
    "If the area, the incident or the number of people is missing, Raksha asks out loud and listens for your answer.": ["इलाका, घटना या लोगों की संख्या छूटी हो तो रक्षा बोलकर पूछता है और आपका जवाब सुनता है।", "परिसर, घटना किंवा लोकांची संख्या राहिली असेल तर रक्षा बोलून विचारतो आणि उत्तर ऐकतो."],
    "A prioritised report lands on a live map with the reasons behind its score, grouped with similar reports nearby.": ["प्राथमिकता वाली रिपोर्ट लाइव नक्शे पर स्कोर के कारणों के साथ आती है, पास की समान रिपोर्टों के साथ जुड़ी हुई।", "प्राधान्यक्रमाचा अहवाल थेट नकाशावर गुणांच्या कारणांसह येतो, जवळच्या तशाच अहवालांसोबत जोडलेला."],
    "What is inside": ["अंदर क्या है", "आत काय आहे"], "Public view": ["सार्वजनिक दृश्य", "सार्वजनिक दृश्य"], "Control room": ["कंट्रोल रूम", "नियंत्रण कक्ष"], "Situation report": ["स्थिति रिपोर्ट", "परिस्थिती अहवाल"],
    "Guided voice report with a live location map.": ["लाइव लोकेशन नक्शे के साथ आवाज़ से रिपोर्ट।", "थेट लोकेशन नकाशासह आवाजाने अहवाल."],
    "Anonymised live map and spoken Q&A for citizens.": ["नागरिकों के लिए गुमनाम लाइव नक्शा और बोलकर सवाल-जवाब।", "नागरिकांसाठी निनावी थेट नकाशा आणि बोलून प्रश्नोत्तरे."],
    "Explainable priorities, hotspots and resource needs.": ["समझाने योग्य प्राथमिकताएँ, हॉटस्पॉट और संसाधन ज़रूरतें।", "स्पष्ट करता येणारे प्राधान्य, हॉटस्पॉट आणि संसाधनांची गरज."],
    "One-click briefing in English, Hindi or Marathi.": ["अंग्रेज़ी, हिन्दी या मराठी में एक क्लिक में ब्रीफिंग।", "इंग्रजी, हिंदी किंवा मराठीत एका क्लिकमध्ये माहिती."],
    "Ready? Tell us what is happening.": ["तैयार? बताइए क्या हो रहा है।", "तयार? काय होत आहे ते सांगा."], "Start a voice report": ["आवाज़ से रिपोर्ट शुरू करें", "आवाजाने अहवाल सुरू करा"],
    "01 · Report": ["01 · रिपोर्ट", "01 · अहवाल"], "02 · Public view": ["02 · सार्वजनिक दृश्य", "02 · सार्वजनिक दृश्य"], "03 · Control room": ["03 · कंट्रोल रूम", "03 · नियंत्रण कक्ष"],
    "04 · Assistant": ["04 · सहायक", "04 · सहाय्यक"], "05 · Situation report": ["05 · स्थिति रिपोर्ट", "05 · परिस्थिती अहवाल"],
    // report
    "Tell us what is happening.": ["हमें बताइए क्या हो रहा है।", "काय होत आहे ते आम्हाला सांगा."],
    "Tap the microphone and speak in Marathi, Hindi or English. Raksha will ask for anything that is missing, then send a clear report to the control room.":
      ["माइक दबाकर मराठी, हिन्दी या अंग्रेज़ी में बोलिए। जो छूटा हो रक्षा पूछेगा, फिर कंट्रोल रूम को साफ़ रिपोर्ट भेजेगा।", "माइक दाबून मराठी, हिंदी किंवा इंग्रजीत बोला. राहिलेले रक्षा विचारेल, मग नियंत्रण कक्षाला स्पष्ट अहवाल पाठवेल."],
    "Describe": ["बताएँ", "सांगा"], "Answer": ["जवाब दें", "उत्तर द्या"], "Speak in": ["भाषा", "भाषा"], "Emergency? Call 112": ["आपातकाल? 112 पर कॉल करें", "आपत्कालीन? 112 वर कॉल करा"],
    "Or type here and press Enter": ["या यहाँ लिखकर Enter दबाएँ", "किंवा येथे लिहून Enter दाबा"], "Send": ["भेजें", "पाठवा"], "Share my location": ["मेरी लोकेशन साझा करें", "माझे स्थान शेअर करा"],
    "Try an example": ["एक उदाहरण आज़माएँ", "एक उदाहरण वापरून पहा"], "In an emergency call": ["आपातकाल में कॉल करें", "आपत्कालीन स्थितीत कॉल करा"], ".": [".", "."],
    "English · collapse": ["अंग्रेज़ी · इमारत गिरना", "इंग्रजी · इमारत कोसळणे"], "Vague · needs follow-up": ["अस्पष्ट · फ़ॉलो-अप ज़रूरी", "अस्पष्ट · पाठपुरावा हवा"], "हिन्दी · vague": ["हिन्दी · अस्पष्ट", "हिंदी · अस्पष्ट"],
    "Hello. Tap the microphone and tell me what is happening. You can also share your location.": ["नमस्ते। माइक दबाइए और बताइए क्या हो रहा है। आप अपनी लोकेशन भी साझा कर सकते हैं।", "नमस्कार. माइक दाबा आणि काय होत आहे ते सांगा. तुम्ही तुमचे स्थानही शेअर करू शकता."],
    "Tap the microphone and describe what is happening.": ["माइक दबाइए और बताइए क्या हो रहा है।", "माइक दाबा आणि काय होत आहे ते सांगा."],
    "Listening… speak now.": ["सुन रहा हूँ… अब बोलिए।", "ऐकत आहे… आता बोला."], "Listening for your answer…": ["आपका जवाब सुन रहा हूँ…", "तुमचे उत्तर ऐकत आहे…"],
    "Understanding your report…": ["आपकी रिपोर्ट समझ रहा हूँ…", "तुमचा अहवाल समजून घेत आहे…"], "Raksha is speaking…": ["रक्षा बोल रहा है…", "रक्षा बोलत आहे…"], "Transcribing…": ["लिख रहा हूँ…", "लिहून घेत आहे…"],
    "Recording… tap the microphone again when you are done.": ["रिकॉर्ड हो रहा है… पूरा होने पर माइक फिर दबाइए।", "रेकॉर्डिंग सुरू… झाल्यावर माइक पुन्हा दाबा."],
    "Report sent. A person in the control room will review it.": ["रिपोर्ट भेज दी गई। कंट्रोल रूम का कोई व्यक्ति इसे देखेगा।", "अहवाल पाठवला. नियंत्रण कक्षातील व्यक्ती तो तपासेल."],
    "Getting your location…": ["आपकी लोकेशन ली जा रही है…", "तुमचे स्थान मिळवत आहे…"],
    "Location attached. Now tap the microphone and tell me what is happening.": ["लोकेशन जुड़ गई। अब माइक दबाकर बताइए क्या हो रहा है।", "स्थान जोडले. आता माइक दाबून काय होत आहे ते सांगा."],
    "Say the area name, or tap \"Share my location\".": ["इलाके का नाम बोलिए, या \"मेरी लोकेशन साझा करें\" दबाइए।", "परिसराचे नाव सांगा, किंवा \"माझे स्थान शेअर करा\" दाबा."],
    "I did not catch that. Tap the microphone and try again.": ["मैं समझ नहीं पाया। माइक दबाकर फिर कोशिश कीजिए।", "मला ऐकू आले नाही. माइक दाबून पुन्हा प्रयत्न करा."],
    "Microphone blocked. Allow mic access in the address bar, or type below.": ["माइक बंद है। एड्रेस बार में माइक की अनुमति दें, या नीचे लिखें।", "माइक बंद आहे. अॅड्रेस बारमध्ये परवानगी द्या, किंवा खाली लिहा."],
    "This browser has no speech recognition. Use Chrome or Edge, or type below.": ["इस ब्राउज़र में वॉइस पहचान नहीं है। Chrome या Edge इस्तेमाल करें, या नीचे लिखें।", "या ब्राउझरमध्ये आवाज ओळख नाही. Chrome किंवा Edge वापरा, किंवा खाली लिहा."],
    "Sent to the control room": ["कंट्रोल रूम को भेजा गया", "नियंत्रण कक्षाला पाठवले"], "Where": ["कहाँ", "कुठे"], "People affected": ["प्रभावित लोग", "बाधित लोक"], "Not stated": ["नहीं बताया", "सांगितले नाही"],
    "Help likely needed": ["संभावित ज़रूरी मदद", "संभाव्य आवश्यक मदत"], "What you told us": ["आपने क्या बताया", "तुम्ही काय सांगितले"], "What is happening?": ["क्या हो रहा है?", "काय होत आहे?"],
    "Raksha's reply": ["रक्षा का जवाब", "रक्षाचे उत्तर"], "Listen again": ["फिर सुनें", "पुन्हा ऐका"], "Report something else": ["कुछ और रिपोर्ट करें", "दुसरी नोंद करा"],
    "Your shared location": ["आपकी साझा लोकेशन", "तुमचे शेअर केलेले स्थान"], "Not shared": ["साझा नहीं", "शेअर केले नाही"], "your location": ["आपकी लोकेशन", "तुमचे स्थान"],
    // public
    "Public view": ["सार्वजनिक दृश्य", "सार्वजनिक दृश्य"], "What is happening, right now.": ["अभी क्या हो रहा है।", "आत्ता काय होत आहे."],
    "Every active citizen report on one map, updated live. Reports are anonymised and many are not yet verified. Ask a question below by voice or text.": ["हर सक्रिय नागरिक रिपोर्ट एक नक्शे पर, लाइव अपडेट। रिपोर्ट गुमनाम हैं और कई अभी सत्यापित नहीं। नीचे आवाज़ या लिखकर सवाल पूछिए।", "प्रत्येक सक्रिय नागरिक अहवाल एका नकाशावर, थेट अपडेट. अहवाल निनावी आहेत आणि अनेक अजून पडताळलेले नाहीत. खाली आवाजाने किंवा लिहून प्रश्न विचारा."],
    "Read this first.": ["पहले यह पढ़ें।", "आधी हे वाचा."],
    "These are reports from members of the public, not official alerts. A filled pin has been verified by a person; a hollow pin has not. No pin in your area does not mean it is safe. For official warnings follow IMD, NDMA and local authorities. If anyone is in danger, call":
      ["ये आम नागरिकों की रिपोर्ट हैं, आधिकारिक चेतावनी नहीं। भरा हुआ पिन किसी व्यक्ति ने सत्यापित किया है; खाली पिन नहीं। आपके इलाके में पिन न होने का मतलब सुरक्षित होना नहीं है। आधिकारिक चेतावनी के लिए IMD, NDMA और स्थानीय प्रशासन का पालन करें। कोई खतरे में हो तो कॉल करें",
       "हे सामान्य नागरिकांचे अहवाल आहेत, अधिकृत इशारे नाहीत. भरलेला पिन एका व्यक्तीने पडताळला आहे; रिकामा नाही. तुमच्या परिसरात पिन नसणे म्हणजे सुरक्षित असे नाही. अधिकृत इशाऱ्यांसाठी IMD, NDMA आणि स्थानिक प्रशासनाचे अनुसरण करा. कोणी धोक्यात असेल तर कॉल करा"],
    "Active reports": ["सक्रिय रिपोर्ट", "सक्रिय अहवाल"], "Verified by a person": ["व्यक्ति द्वारा सत्यापित", "व्यक्तीने पडताळलेले"], "Awaiting verification": ["सत्यापन की प्रतीक्षा", "पडताळणीच्या प्रतीक्षेत"], "Areas with several reports": ["कई रिपोर्ट वाले इलाके", "अनेक अहवाल असलेले परिसर"],
    "All incident types": ["सभी घटना प्रकार", "सर्व घटना प्रकार"], "All reports": ["सभी रिपोर्ट", "सर्व अहवाल"], "Verified only": ["केवल सत्यापित", "फक्त पडताळलेले"], "Unverified only": ["केवल असत्यापित", "फक्त असत्यापित"],
    "Search an area, e.g. Kothrud": ["इलाका खोजें, जैसे कोथरूड", "परिसर शोधा, उदा. कोथरूड"], "Language": ["भाषा", "भाषा"], "Auto-detect": ["अपने आप पहचानें", "आपोआप ओळखा"],
    "Verified": ["सत्यापित", "पडताळलेले"], "Not yet verified": ["अभी सत्यापित नहीं", "अजून पडताळलेले नाही"], "Several reports in one area": ["एक इलाके में कई रिपोर्ट", "एका परिसरात अनेक अहवाल"], "Show all reports": ["सभी रिपोर्ट दिखाएँ", "सर्व अहवाल दाखवा"],
    "Ask": ["पूछें", "विचारा"], "Ask about the situation.": ["स्थिति के बारे में पूछिए।", "परिस्थितीबद्दल विचारा."],
    "Ask in English, Hindi or Marathi, by typing or speaking. Answers come only from the reports shown above, and the matching pins light up on the map.": ["अंग्रेज़ी, हिन्दी या मराठी में लिखकर या बोलकर पूछिए। जवाब केवल ऊपर दिखी रिपोर्टों से आते हैं और संबंधित पिन नक्शे पर चमकते हैं।", "इंग्रजी, हिंदी किंवा मराठीत लिहून किंवा बोलून विचारा. उत्तरे फक्त वरील अहवालांवरून येतात आणि संबंधित पिन नकाशावर उजळतात."],
    "e.g. Is there flooding near Karve Road?": ["जैसे: कर्वे रोड के पास बाढ़ है?", "उदा. कर्वे रोडजवळ पूर आहे का?"], "Voice": ["आवाज़", "आवाज"],
    "Ask what is happening in your area, which places are affected, what to do, or which numbers to call. I can only describe citizen reports. I cannot confirm that anywhere is safe. You can ask in English, Hindi or Marathi, by typing or by voice.":
      ["पूछिए आपके इलाके में क्या हो रहा है, कौन से इलाके प्रभावित हैं, क्या करें, या किन नंबरों पर कॉल करें। मैं सिर्फ़ नागरिक रिपोर्टें बता सकता हूँ। मैं किसी जगह के सुरक्षित होने की पुष्टि नहीं कर सकता।", "तुमच्या परिसरात काय होत आहे, कोणते भाग बाधित आहेत, काय करावे किंवा कोणत्या क्रमांकावर कॉल करावा ते विचारा. मी फक्त नागरिक अहवाल सांगू शकतो. कोणतेही ठिकाण सुरक्षित असल्याची खात्री देऊ शकत नाही."],
    "No active reports right now.": ["अभी कोई सक्रिय रिपोर्ट नहीं।", "सध्या कोणताही सक्रिय अहवाल नाही."], "Nothing matches these filters.": ["इन फ़िल्टर से कुछ नहीं मिला।", "या फिल्टरशी काहीही जुळत नाही."],
    "Unverified": ["असत्यापित", "असत्यापित"], "just now": ["अभी", "आत्ताच"], "voice": ["आवाज़", "आवाज"], "Location not yet known": ["स्थान अभी अज्ञात", "ठिकाण अजून माहीत नाही"],
    "What was reported": ["क्या रिपोर्ट हुआ", "काय कळवले"], "English": ["अंग्रेज़ी", "इंग्रजी"], "Help being asked for": ["मांगी गई मदद", "मागितलेली मदत"], "Listen to advice": ["सलाह सुनें", "सल्ला ऐका"], "What you can do": ["आप क्या कर सकते हैं", "तुम्ही काय करू शकता"],
    // control room
    "Live incident picture": ["लाइव घटना स्थिति", "थेट घटना चित्र"], "Load demo data": ["डेमो डेटा लोड करें", "डेमो डेटा लोड करा"], "Clear all": ["सब हटाएँ", "सर्व काढा"],
    "Critical": ["अत्यंत गंभीर", "अतिगंभीर"], "People reported affected": ["प्रभावित बताए गए लोग", "बाधित कळवलेले लोक"], "Hotspot areas": ["हॉटस्पॉट इलाके", "हॉटस्पॉट परिसर"], "Need follow-up": ["फ़ॉलो-अप ज़रूरी", "पाठपुरावा हवा"],
    "All priorities": ["सभी प्राथमिकताएँ", "सर्व प्राधान्य"], "High": ["उच्च", "उच्च"], "Medium": ["मध्यम", "मध्यम"], "Low": ["निम्न", "कमी"], "Open reports": ["खुली रिपोर्ट", "खुले अहवाल"],
    "False alarm": ["झूठा अलार्म", "खोटा इशारा"], "Resolved": ["हल हुआ", "निकाली"], "Auto-refreshing every 6 seconds": ["हर 6 सेकंड में अपने आप रिफ़्रेश", "दर 6 सेकंदांनी आपोआप रिफ्रेश"],
    "No reports yet.": ["अभी कोई रिपोर्ट नहीं।", "अजून अहवाल नाही."], "Submit one from the Report tab, or press “Load demo data”.": ["रिपोर्ट टैब से भेजें, या “डेमो डेटा लोड करें” दबाएँ।", "अहवाल टॅबमधून पाठवा, किंवा “डेमो डेटा लोड करा” दाबा."],
    "Verified by a human": ["इंसान द्वारा सत्यापित", "माणसाने पडताळलेले"], "Marked false alarm": ["झूठा अलार्म चिह्नित", "खोटा इशारा म्हणून नोंद"], "Location unknown": ["स्थान अज्ञात", "ठिकाण अज्ञात"], "incomplete": ["अधूरी", "अपूर्ण"],
    "Original report": ["मूल रिपोर्ट", "मूळ अहवाल"], "English translation": ["अंग्रेज़ी अनुवाद", "इंग्रजी भाषांतर"], "Why this priority": ["यह प्राथमिकता क्यों", "हे प्राधान्य का"], "Resources likely needed": ["संभावित ज़रूरी संसाधन", "संभाव्य आवश्यक संसाधने"],
    "Missing information": ["छूटी जानकारी", "राहिलेली माहिती"], "Mark verified": ["सत्यापित करें", "पडताळले म्हणून नोंदवा"], "Reopen": ["फिर खोलें", "पुन्हा उघडा"], "Listen to reply sent": ["भेजा गया जवाब सुनें", "पाठवलेले उत्तर ऐका"],
    "Location": ["स्थान", "ठिकाण"], "Priority score": ["प्राथमिकता स्कोर", "प्राधान्य गुण"], "Confidence · corroboration": ["विश्वसनीयता · पुष्टि", "विश्वासार्हता · पुष्टी"], "Listen to reply": ["जवाब सुनें", "उत्तर ऐका"], "Listen": ["सुनें", "ऐका"],
    "Flood / waterlogging": ["बाढ़ / जलभराव", "पूर / पाणी साचणे"], "Fire": ["आग", "आग"], "Landslide / mudslide": ["भूस्खलन", "दरड / भूस्खलन"], "Building / wall collapse": ["इमारत/दीवार ढहना", "इमारत/भिंत कोसळणे"],
    "Medical emergency": ["चिकित्सा आपात स्थिति", "वैद्यकीय आपत्ती"], "Electrical hazard": ["बिजली का खतरा", "विजेचा धोका"], "Fallen tree / road blocked": ["पेड़ गिरना / सड़क बंद", "झाड पडणे / रस्ता बंद"], "Earthquake": ["भूकंप", "भूकंप"], "Unclassified emergency": ["अवर्गीकृत आपात स्थिति", "अवर्गीकृत आपत्ती"],
    "Rescue boats": ["बचाव नौकाएँ", "बचाव बोटी"], "Rescue team": ["बचाव दल", "बचाव पथक"], "Ambulance / medical": ["एम्बुलेंस / चिकित्सा", "रुग्णवाहिका / वैद्यकीय"], "Fire brigade": ["दमकल", "अग्निशमन दल"], "Shelter": ["आश्रय", "निवारा"],
    "Food & drinking water": ["भोजन और पानी", "अन्न आणि पाणी"], "Power cut-off": ["बिजली बंद करना", "वीजपुरवठा खंडित करणे"], "Road clearing": ["सड़क साफ़ करना", "रस्ता मोकळा करणे"], "Police / traffic": ["पुलिस / यातायात", "पोलीस / वाहतूक"],
    // assistant + sitrep + footer
    "Ask the control room anything.": ["कंट्रोल रूम से कुछ भी पूछिए।", "नियंत्रण कक्षाला काहीही विचारा."],
    "It reads the live reports and answers in your language. It summarises and prioritises; it never dispatches or decides.": ["यह लाइव रिपोर्ट पढ़कर आपकी भाषा में जवाब देता है। यह सारांश और प्राथमिकता बताता है; कभी मदद नहीं भेजता, निर्णय नहीं लेता।", "हा थेट अहवाल वाचून तुमच्या भाषेत उत्तर देतो. सारांश व प्राधान्य सांगतो; मदत पाठवत नाही, निर्णय घेत नाही."],
    "Ask the control room anything. e.g. Which reports need immediate human review?": ["", ""],
    "e.g. Which reports need immediate human review?": ["जैसे: किन रिपोर्टों को तुरंत मानवीय समीक्षा चाहिए?", "उदा. कोणत्या अहवालांना तात्काळ मानवी तपासणी हवी?"],
    "Ask me about the live reports. For example: which reports need immediate review, where the hotspots are, or what resources are needed. You can ask in English, Hindi or Marathi.": ["लाइव रिपोर्ट के बारे में पूछिए। जैसे: किन्हें तुरंत समीक्षा चाहिए, हॉटस्पॉट कहाँ हैं, या कौन से संसाधन चाहिए।", "थेट अहवालांबद्दल विचारा. उदा. कोणाला तात्काळ तपासणी हवी, हॉटस्पॉट कुठे आहेत किंवा कोणती संसाधने हवीत."],
    "One-click SITREP": ["एक क्लिक में SITREP", "एका क्लिकमध्ये SITREP"], "Generate": ["बनाएँ", "तयार करा"], "Copy": ["कॉपी", "कॉपी"], "Print": ["प्रिंट", "प्रिंट"],
    "Press Generate to compile every active report into a briefing for authorities, in English, Hindi or Marathi.": ["हर सक्रिय रिपोर्ट को अधिकारियों के लिए ब्रीफिंग बनाने हेतु “बनाएँ” दबाइए।", "प्रत्येक सक्रिय अहवालाचे अधिकाऱ्यांसाठी संक्षिप्त माहितीपत्र करण्यासाठी “तयार करा” दाबा."],
    "Raksha is a decision-support prototype. Reports are unverified and a human always decides. In an emergency call 112.": ["रक्षा निर्णय-सहायता प्रोटोटाइप है। रिपोर्ट असत्यापित हैं और निर्णय हमेशा इंसान लेता है। आपातकाल में 112 पर कॉल करें।", "रक्षा हा निर्णय-सहाय्य प्रोटोटाइप आहे. अहवाल असत्यापित आहेत आणि निर्णय नेहमी माणूस घेतो. आपत्कालीन स्थितीत 112 वर कॉल करा."]
  };
  const PPL = ['people', 'लोग', 'लोक'];
  const SKIP = 'script,style,textarea,canvas,.leaflet-container,.t4,.orig,.me,#langgate';
  const IDX = { en: -1, hi: 0, mr: 1 };
  const SAVED = 'raksha_lang';
  let lang = 'en';
  const orig = new WeakMap();

  const look = (s, i) => (D[s] && D[s][i]) ? D[s][i] : null;
  function tr(s, i) {
    const k = s.trim(); if (!k) return null;
    let o = look(k, i); if (o) return o;
    let m;
    if ((m = k.match(/^(\d+) min ago$/))) return m[1] + [' मिनट पहले', ' मिनिटांपूर्वी'][i];
    if ((m = k.match(/^(\d+) h ago$/))) return m[1] + [' घंटे पहले', ' तासांपूर्वी'][i];
    if ((m = k.match(/^(\d+) d ago$/))) return m[1] + [' दिन पहले', ' दिवसांपूर्वी'][i];
    if ((m = k.match(/^×(\d+) nearby$/))) return '×' + m[1] + [' पास में', ' जवळ'][i];
    if ((m = k.match(/^Report #(\d+) · unverified citizen report$/))) return [`रिपोर्ट #${m[1]} · असत्यापित नागरिक रिपोर्ट`, `अहवाल #${m[1]} · असत्यापित नागरिक अहवाल`][i];
    if ((m = k.match(/^#(\d+) · score (\d+) · (.*)$/))) return `#${m[1]} · ${['स्कोर', 'गुण'][i]} ${m[2]} · ${tr(m[3], i) || m[3]}`;
    if ((m = k.match(/^I understood: (.*)\.$/))) {
      let inner = m[1], ppl = '', pm = inner.match(/, (\d+) people$/);
      if (pm) { ppl = ', ' + pm[1] + ' ' + PPL[i + 1]; inner = inner.slice(0, pm.index); }
      const [lab, place] = inner.split(' near ');
      const p = place ? ([' के पास ', ' जवळ '][i] + (look(place, i) || place)) : '';
      return [`मैं समझा: `, `मला समजले: `][i] + (look(lab, i) || lab) + p + ppl + '.';
    }
    if ((m = k.match(/^(\d+) active citizen reports?\b/))) return null;
    return null;
  }
  function node(n) {
    const p = n.parentElement; if (!p || p.closest(SKIP)) return;
    if (!orig.has(n)) orig.set(n, n.nodeValue);
    const o = orig.get(n), i = IDX[lang];
    if (i < 0) { if (n.nodeValue !== o) n.nodeValue = o; return; }
    const t = tr(o, i);
    n.nodeValue = t ? o.match(/^\s*/)[0] + t + o.match(/\s*$/)[0] : o;
  }
  const ATTR = ['placeholder', 'aria-label', 'title'];
  function attrs(el) {
    if (el.closest && el.closest('#langgate')) return;
    ATTR.forEach(a => {
      if (!el.hasAttribute(a)) return;
      const key = 'data-o-' + a;
      if (!el.hasAttribute(key)) el.setAttribute(key, el.getAttribute(a));
      const base = el.getAttribute(key), i = IDX[lang], t = i < 0 ? null : tr(base, i);
      el.setAttribute(a, t || base);
    });
  }
  function apply(root) {
    if (root.nodeType === 3) return node(root);
    if (root.nodeType !== 1 || root.matches(SKIP)) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) node(n);
    attrs(root); root.querySelectorAll('[placeholder],[aria-label],[title]').forEach(attrs);
  }

  function setLang(l, fromUser) {
    lang = l; localStorage.setItem(SAVED, l);
    document.documentElement.lang = l;
    apply(document.body);
    ['#vf-lang', '#lang', '#p-lang', '#sitrep-lang', '#va-lang'].forEach(s => {
      const e = $(s); if (e && e.value !== l) { e.value = l; e.dispatchEvent(new Event('change', { bubbles: true })); }
    });
    $$('#ui-lang button').forEach(b => b.classList.toggle('on', b.dataset.l === l));
    if (fromUser) closeGate();
  }
  function closeGate() {
    const g = $('#langgate'); if (!g) return;
    g.classList.add('out'); document.body.classList.remove('lg-open');
    setTimeout(() => g.remove(), 700);
  }

  document.addEventListener('click', e => {
    const b = e.target.closest('#langgate [data-l], #ui-lang [data-l]');
    if (b) setLang(b.dataset.l, true);
  });
  new MutationObserver(list => list.forEach(m => m.addedNodes.forEach(n => { if (lang !== 'en') apply(n); }))).observe(document.body, { childList: true, subtree: true });

  // The picker shows on every visit. A previously chosen language is applied quietly underneath it.
  const saved = localStorage.getItem(SAVED);
  if (saved && IDX[saved] !== undefined) setLang(saved, false);
  document.body.classList.add('lg-open');
  $$('#ui-lang button').forEach(b => b.classList.toggle('on', b.dataset.l === lang));
})();