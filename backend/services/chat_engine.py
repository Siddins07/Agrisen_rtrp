import os
import json
import re

import httpx
from .chatbot_rag import rag_service


SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
    "ml": "Malayalam",
}


FACTOR_LABELS = {
    "en": {
        "soil_match": "soil and season",
        "seasonal": "seasonal fit",
        "rainfall": "rainfall and moisture",
        "market": "market demand",
    },
    "hi": {
        "soil_match": "मिट्टी और मौसम",
        "seasonal": "मौसमी अनुकूलता",
        "rainfall": "वर्षा और नमी",
        "market": "बाजार मांग",
    },
    "te": {
        "soil_match": "నేల మరియు ఋతువు",
        "seasonal": "ఋతు సరిపోువు",
        "rainfall": "వర్షపాతం మరియు తేమ",
        "market": "మార్కెట్ డిమాండ్",
    },
    "ta": {
        "soil_match": "மண் மற்றும் பருவம்",
        "seasonal": "பருவ பொருத்தம்",
        "rainfall": "மழை மற்றும் ஈரப்பதம்",
        "market": "சந்தை தேவை",
    },
    "kn": {
        "soil_match": "ಮಣ್ಣು ಮತ್ತು ಋತು",
        "seasonal": "ಋತು ಹೊಂದಾಣಿಕೆ",
        "rainfall": "ಮಳೆ ಮತ್ತು ತೇವಾಂಶ",
        "market": "ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ",
    },
    "ml": {
        "soil_match": "മണ്ണും കാലവും",
        "seasonal": "കാലിക പൊരുത്തം",
        "rainfall": "മഴയും ഈർപ്പവും",
        "market": "വിപണി ആവശ്യം",
    },
}


RESPONSE_TEMPLATES = {
    "en": {
        "crop_recommendation": "{crop} is the better fit here. The strongest signals are {top}. With temperature around {temp}°C and rainfall probability near {rain_prob}%, sow within 3-5 days and keep moisture steady for the first 2 weeks.",
        "crop_rotation": "After {crop}, rotate with chickpea or mustard, then return to a cereal in the next season. That sequence breaks pest cycles, improves nitrogen balance, and keeps soil structure healthier.",
        "irrigation_low": "Rain chance is {rain_prob}%, so irrigate every 2-3 days. Use 25-35 mm each time, water early in the morning, and check topsoil moisture daily.",
        "irrigation_high": "Rain chance is {rain_prob}%, so keep watering light. Use one maintenance irrigation every 4-5 days and skip watering for 24 hours after rainfall.",
        "weather_summary": "Weather snapshot: temperature is around {temp}°C and rainfall probability is {rain_prob}%.",
        "fertilizer": "For {crop}, split fertilizer into 3 stages: 40% at sowing, 30% at 20-25 days, and 30% before flowering. Add 2-3 tons compost per acre and irrigate within 12 hours after application.",
        "soil": "To improve soil for {crop}, add 2-3 tons of compost per acre, keep crop residue on the field, and mulch within a week. With humidity at {humidity}%, that will help hold moisture and improve microbial activity.",
        "disease": "Yellow leaves on {crop} usually point to nitrogen deficiency, overwatering, or pests. Check the lower leaves first, reduce excess irrigation, and correct nutrients within 48 hours.",
        "market": "For {crop}, watch mandi prices twice a week and sell in 2-3 lots instead of one bulk sale. Keep 20-30% of stock if prices are rising and set a minimum target before harvest.",
        "general": "Keep the crop on schedule: inspect fields every 2-3 days, irrigate based on soil moisture, and fix nutrient stress within 48 hours. That routine usually gives stronger and more stable yields.",
        "fallback": "For {crop}, start with the current weather: temperature around {temp}°C and rainfall probability near {rain_prob}%. If the question is about a crop, soil, irrigation, fertilizer, rotation, disease, or market, I can narrow it down further.",
        "timeout": "Chat request timed out. Please retry with a shorter question.",
        "prompt": "Respond only in English.",
        "domain_error": "I am AgriSen's agricultural assistant.\n\nPlease ask questions related to:\n• Crops\n• Soil\n• Irrigation\n• Fertilizers\n• Diseases\n• Weather\n• Market Trends\n• Farming Practices",
    },
    "hi": {
        "crop_recommendation": "{crop} इस खेत के लिए सबसे उपयुक्त है। सबसे मजबूत संकेत {top} हैं। लगभग {temp}°C तापमान और {rain_prob}% वर्षा संभावना में, 3-5 दिनों में बुवाई करें और पहले 2 हफ्तों तक नमी बनाए रखें।",
        "crop_rotation": "{crop} के बाद चना या सरसों लें, फिर अगली ऋतु में अनाज लगाएं। इससे कीट चक्र टूटते हैं, नाइट्रोजन संतुलन सुधरता है, और मिट्टी की बनावट बेहतर रहती है।",
        "irrigation_low": "वर्षा संभावना {rain_prob}% है, इसलिए हर 2-3 दिन में सिंचाई करें। हर बार 25-35 मिमी पानी दें, सुबह जल्दी पानी दें, और ऊपर की मिट्टी की नमी रोज़ जांचें।",
        "irrigation_high": "वर्षा संभावना {rain_prob}% है, इसलिए पानी हल्का रखें। हर 4-5 दिन में एक रखरखाव सिंचाई करें और बारिश के 24 घंटे बाद तक पानी न दें।",
        "weather_summary": "मौसम सारांश: तापमान लगभग {temp}°C है और वर्षा संभावना {rain_prob}% है।",
        "fertilizer": "{crop} के लिए उर्वरक को 3 चरणों में दें: 40% बुवाई पर, 30% 20-25 दिन बाद, और 30% फूल आने से पहले। प्रति एकड़ 2-3 टन खाद जोड़ें और डालने के 12 घंटे के भीतर सिंचाई करें।",
        "soil": "{crop} की मिट्टी सुधारने के लिए प्रति एकड़ 2-3 टन सड़ी हुई खाद डालें, फसल अवशेष खेत में रखें, और एक सप्ताह के भीतर मल्च करें। {humidity}% आर्द्रता पर इससे नमी बनी रहेगी और सूक्ष्मजीव सक्रिय रहेंगे।",
        "disease": "{crop} की पत्तियों का पीला होना अक्सर नाइट्रोजन की कमी, अधिक सिंचाई, या कीट दबाव की ओर इशारा करता है। नीचे की पत्तियाँ पहले देखें, अतिरिक्त सिंचाई कम करें, और 48 घंटे में पोषक सुधार करें।",
        "market": "{crop} के लिए मंडी भाव हफ्ते में दो बार देखें और एक साथ बेचने के बजाय 2-3 हिस्सों में बेचें। भाव बढ़ रहे हों तो 20-30% स्टॉक रखें और कटाई से पहले न्यूनतम लक्ष्य तय करें।",
        "general": "फसल को समय पर देखते रहें: हर 2-3 दिन में खेत जांचें, मिट्टी की नमी के अनुसार सिंचाई करें, और 48 घंटे में पोषक तनाव सुधारें। इससे आम तौर पर उपज अधिक और स्थिर रहती है।",
        "fallback": "{crop} के लिए अभी के मौसम से शुरू करें: तापमान लगभग {temp}°C है और वर्षा संभावना {rain_prob}% है। अगर प्रश्न फसल, मिट्टी, सिंचाई, उर्वरक, फसल चक्र, रोग, या बाजार से जुड़ा है, तो मैं इसे और सटीक कर सकता हूँ।",
        "timeout": "चैट अनुरोध का समय समाप्त हो गया। कृपया छोटा प्रश्न पूछें।",
        "prompt": "केवल हिंदी में उत्तर दें।",
        "domain_error": "मैं अग्रिसेन का कृषि सहायक हूँ। कृपया इनसे संबंधित प्रश्न पूछें:\n• फसलें\n• मिट्टी\n• सिंचाई\n• उर्वरक\n• बीमारियाँ\n• मौसम\n• बाज़ार के रुझान\n• खेती के तरीके",
    },
    "te": {
        "crop_recommendation": "{crop} ఈ పొలానికి మంచి సరిపోలిక. బలమైన సంకేతాలు {top}. ఉష్ణోగ్రత సుమారు {temp}°C మరియు వర్షపాతం అవకాశం {rain_prob}% ఉన్నప్పుడు, 3-5 రోజుల్లో విత్తండి మరియు మొదటి 2 వారాలు తేమను స్థిరంగా ఉంచండి.",
        "crop_rotation": "{crop} తర్వాత శనగ లేదా ఆవాలు, ఆపై తదుపరి సీజన్‌లో ధాన్య పంట వేయండి. ఇలా చేస్తే పురుగుల చక్రం చెడిపోతుంది, నత్రజని సమతుల్యం మెరుగవుతుంది, మరియు నేల నిర్మాణం ఆరోగ్యంగా ఉంటుంది.",
        "irrigation_low": "వర్షపాతం అవకాశం {rain_prob}% కావడంతో ప్రతి 2-3 రోజులకు నీటిపారుదల చేయండి. ప్రతి సారి 25-35 మిమీ నీరు ఇవ్వండి, ఉదయం తొందరగా నీరు పెట్టండి, మరియు పై మట్టిలో తేమను రోజూ చూసుకోండి.",
        "irrigation_high": "వర్షపాతం అవకాశం {rain_prob}% కావడంతో నీటిపారుదలను తేలికగా ఉంచండి. ప్రతి 4-5 రోజులకు ఒక సంరక్షణ నీటిపారుదల చేయండి, వర్షం తర్వాత 24 గంటలు నీరు పెట్టవద్దు.",
        "weather_summary": "వాతావరణ సారాంశం: ఉష్ణోగ్రత సుమారు {temp}°C, వర్షపాతం అవకాశం {rain_prob}%.",
        "fertilizer": "{crop} కోసం ఎరువును 3 దశల్లో వేయండి: విత్తే సమయంలో 40%, 20-25 రోజుల తర్వాత 30%, పూవుల ముందు 30%. ఎకరాకు 2-3 టన్నుల కంపోస్ట్ జోడించి, వేయిన 12 గంటల్లో నీటిపారుదల చేయండి.",
        "soil": "{crop} కోసం నేలను మెరుగుపరచడానికి ఎకరాకు 2-3 టన్నుల బాగా కుళ్లిన కంపోస్ట్ వేయండి, పంట అవశేషాలను పొలంలో ఉంచండి, మరియు ఒక వారం లోపల మల్చ్ చేయండి. {humidity}% ఆర్ద్రతలో ఇది తేమను నిలుపుతుంది మరియు సూక్ష్మజీవుల చర్యను పెంచుతుంది.",
        "disease": "{crop} ఆకులు పసుపు పడడం సాధారణంగా నత్రజని లోపం, ఎక్కువ నీరు, లేదా పురుగు దాడిని సూచిస్తుంది. కింది ఆకులను ముందుగా చూడండి, అదనపు నీటిపారుదల తగ్గించండి, మరియు 48 గంటల్లో పోషక సవరణ చేయండి.",
        "market": "{crop} కోసం మార్కెట్ ధరలను వారానికి రెండుసార్లు చూడండి మరియు ఒకేసారి కాకుండా 2-3 భాగాలుగా అమ్మండి. ధరలు పెరుగుతున్నప్పుడు 20-30% నిల్వ ఉంచండి, మరియు కోత ముందు కనీస లక్ష్యాన్ని పెట్టుకోండి.",
        "general": "పంటను సమయానికి చూసుకుంటూ ఉండండి: ప్రతి 2-3 రోజులకు పొలం పరిశీలించండి, నేల తేమ ఆధారంగా నీటిపారుదల చేయండి, మరియు 48 గంటల్లో పోషక ఒత్తిడిని సరిచేయండి. ఇలా చేస్తే దిగుబడి సాధారణంగా మెరుగ్గా, స్థిరంగా ఉంటుంది.",
        "fallback": "{crop} కోసం ప్రస్తుత వాతావరణంతో ప్రారంభించండి: ఉష్ణోగ్రత సుమారు {temp}°C మరియు వర్షపాతం అవకాశం {rain_prob}%. ప్రశ్న పంట, నేల, నీటిపారుదల, ఎరువు, పంట మార్పిడి, రోగం, లేదా మార్కెట్ గురించి అయితే, నేను దానిని ఇంకా స్పష్టంగా చెబుతాను.",
        "timeout": "చాట్ అభ్యర్థన సమయం ముగిసింది. దయచేసి చిన్న ప్రశ్న అడగండి.",
        "prompt": "తెలుగులో మాత్రమే సమాధానం ఇవ్వండి.",
        "domain_error": "నేను అగ్రిసెన్ వ్యవసాయ సహాయకుడిని. దయచేసి వీటికి సంబంధించిన ప్రశ్నలను అడగండి:\n• పంటలు\n• నేల\n• నీటిపారుదల\n• ఎరువులు\n• వ్యాధులు\n• వాతావరణం\n• మార్కెట్ ధోరణులు\n• వ్యవసాయ పద్ధతులు",
    },
    "ta": {
        "crop_recommendation": "{crop} இந்த வயலுக்கு சிறந்த தேர்வு. வலுவான சைகைகள் {top}. வெப்பநிலை சுமார் {temp}°C மற்றும் மழை வாய்ப்பு {rain_prob}% இருக்கும் போது, 3-5 நாட்களில் விதைத்து முதல் 2 வாரங்கள் ஈரப்பதத்தை நிலையாக வைத்திருங்கள்.",
        "crop_rotation": "{crop} க்கு பிறகு கொண்டைக்கடலை அல்லது கடுகு, பின்னர் அடுத்த பருவத்தில் ஒரு தானியப் பயிர். இதனால் பூச்சி சுழற்சி உடையும், நைட்ரஜன் சமநிலை மேம்படும், மண் அமைப்பு ஆரோக்கியமாக இருக்கும்.",
        "irrigation_low": "மழை வாய்ப்பு {rain_prob}% என்பதால் 2-3 நாட்களுக்கு ஒருமுறை பாசனம் செய்யுங்கள். ஒவ்வொரு முறையும் 25-35 மிமீ தண்ணீர், காலை நேரத்தில் பாசனம், மற்றும் மேல்மண் ஈரப்பதத்தை தினமும் சரிபார்க்கவும்.",
        "irrigation_high": "மழை வாய்ப்பு {rain_prob}% என்பதால் நீரை குறைவாக வைத்திருங்கள். 4-5 நாட்களுக்கு ஒருமுறை பராமரிப்பு பாசனம் செய்யுங்கள், மழைக்குப் பிறகு 24 மணி நேரம் நீர் விடாதீர்கள்.",
        "weather_summary": "வானிலை சுருக்கம்: வெப்பநிலை சுமார் {temp}°C மற்றும் மழை வாய்ப்பு {rain_prob}%.",
        "fertilizer": "{crop} க்கு உரத்தை 3 கட்டங்களாக இடுங்கள்: விதைப்பில் 40%, 20-25 நாளில் 30%, பூக்கும் முன் 30%. ஏக்கருக்கு 2-3 டன் கம்போஸ்ட் சேர்த்து, இடிய 12 மணி நேரத்துக்குள் பாசனம் செய்யுங்கள்.",
        "soil": "{crop} க்கு மண்ணை மேம்படுத்த ஏக்கருக்கு 2-3 டன் நன்கு அழுகிய கம்போஸ்ட் இடுங்கள், பயிர் கழிவுகளை வயலில் விடுங்கள், ஒரு வாரத்துக்குள் மல்ச் செய்யுங்கள். {humidity}% ஈரப்பதத்தில் இது ஈரத்தை தக்கவைத்து நுண்ணுயிர் செயல்பாட்டை மேம்படுத்தும்.",
        "disease": "{crop} இன் இலைகள் மஞ்சளாகுதல் பெரும்பாலும் நைட்ரஜன் குறைபாடு, அதிக பாசனம், அல்லது பூச்சி அழுத்தத்தை குறிக்கும். கீழ் இலைகளை முதலில் பாருங்கள், கூடுதல் பாசனத்தை குறையுங்கள், 48 மணி நேரத்தில் ஊட்டச்சத்து திருத்தம் செய்யுங்கள்.",
        "market": "{crop} க்கு மண்டி விலைகளை வாரத்திற்கு இருமுறை பாருங்கள், ஒரே முறையில் விற்காமல் 2-3 பகுதிகளாக விற்குங்கள். விலை உயர்ந்தால் 20-30% கையிருப்பை வைத்திருங்கள், அறுவடைக்கு முன் குறைந்தபட்ச இலக்கை நிர்ணயிக்கவும்.",
        "general": "பயிரை நேரத்தில் கவனியுங்கள்: 2-3 நாட்களுக்கு ஒருமுறை வயலை பாருங்கள், மண் ஈரப்பதத்தின் அடிப்படையில் பாசனம் செய்யுங்கள், 48 மணி நேரத்தில் ஊட்டச்சத்து அழுத்தத்தை சரி செய்யுங்கள். இதனால் மகசூல் அதிகமாகவும் நிலையாகவும் இருக்கும்.",
        "fallback": "{crop} க்கு தற்போதைய வானிலையுடன் தொடங்குங்கள்: வெப்பநிலை சுமார் {temp}°C, மழை வாய்ப்பு {rain_prob}%. கேள்வி பயிர், மண், பாசனம், உரம், பயிர் சுழற்சி, நோய், அல்லது சந்தை பற்றியது என்றால், அதை மேலும் தெளிவாக சொல்லலாம்.",
        "timeout": "அரட்டை கோரிக்கை காலாவதியானது. தயவுசெய்து சிறிய கேள்வி கேளுங்கள்.",
        "prompt": "தமிழில் மட்டும் பதிலளிக்கவும்.",
        "domain_error": "நான் அக்ரிசென் விவசாய உதவியாளர். தயவுசெய்து இவை தொடர்பான கேள்விகளைக் கேளுங்கள்:\n• பயிர்கள்\n• மண்\n• நீர்ப்பாசனம்\n• உரங்கள்\n• நோய்கள்\n• வானிலை\n• சந்தை போக்குகள்\n• விவசாய முறைகள்",
    },
    "kn": {
        "crop_recommendation": "{crop} ಈ ಹೊಲಕ್ಕೆ ಉತ್ತಮ ಹೊಂದಾಣಿಕೆ. ಬಲವಾದ ಸಂಕೇತಗಳು {top}. ತಾಪಮಾನ ಸುಮಾರು {temp}°C ಮತ್ತು ಮಳೆ ಸಾಧ್ಯತೆ {rain_prob}% ಇರುವಾಗ, 3-5 ದಿನಗಳಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡಿ ಮತ್ತು ಮೊದಲ 2 ವಾರಗಳು ತೇವಾಂಶವನ್ನು ಸ್ಥಿರವಾಗಿಡಿ.",
        "crop_rotation": "{crop} ನಂತರ ಕಡಲೆ ಅಥವಾ ಸಾಸಿವೆ, ನಂತರ ಮುಂದಿನ ಋತುವಿನಲ್ಲಿ ಒಂದು ಧಾನ್ಯ ಬೆಳೆ. ಇದರಿಂದ ಕೀಟ ಚಕ್ರ ಮುರಿಯುತ್ತದೆ, ನೈಟ್ರೋಜನ್ ಸಮತೋಲನ ಸುಧಾರಿಸುತ್ತದೆ, ಮತ್ತು ಮಣ್ಣಿನ ರಚನೆ ಉತ್ತಮವಾಗಿರುತ್ತದೆ.",
        "irrigation_low": "ಮಳೆ ಸಾಧ್ಯತೆ {rain_prob}% ಇರುವುದರಿಂದ 2-3 ದಿನಗಳಿಗೊಮ್ಮೆ ನೀರಾವರಿ ಮಾಡಿ. ಪ್ರತಿ ಬಾರಿ 25-35 ಮಿಮೀ ನೀರು ನೀಡಿ, ಬೆಳಗ್ಗೆ ಬೇಗ ನೀರು ಹಾಕಿ, ಮತ್ತು ಮೇಲ್ಮಣ್ಣಿನ ತೇವಾಂಶವನ್ನು ಪ್ರತಿದಿನ ಪರಿಶೀಲಿಸಿ.",
        "irrigation_high": "ಮಳೆ ಸಾಧ್ಯತೆ {rain_prob}% ಇರುವುದರಿಂದ ನೀರಾವರಿಯನ್ನು ಲಘುವಾಗಿ ಇಡಿ. 4-5 ದಿನಗಳಿಗೊಮ್ಮೆ ನಿರ್ವಹಣಾ ನೀರಾವರಿ ಮಾಡಿ, ಮಳೆಯ ನಂತರ 24 ಗಂಟೆ ನೀರು ಹಾಕಬೇಡಿ.",
        "weather_summary": "ಹವಾಮಾನ ಸಾರಾಂಶ: ತಾಪಮಾನ ಸುಮಾರು {temp}°C ಮತ್ತು ಮಳೆ ಸಾಧ್ಯತೆ {rain_prob}%.",
        "fertilizer": "{crop} ಗೆ ಗೊಬ್ಬರನ್ನು 3 ಹಂತಗಳಲ್ಲಿ ನೀಡಿ: ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ 40%, 20-25 ದಿನಗಳ ನಂತರ 30%, ಹೂವಿಗೆ ಮುನ್ನ 30%. ಎಕರೆಗೆ 2-3 ಟನ್ ಕಾಂಪೋಸ್ಟ್ ಸೇರಿಸಿ ಮತ್ತು ಹಾಕಿದ 12 ಗಂಟೆಗಳೊಳಗೆ ನೀರಾವರಿ ಮಾಡಿ.",
        "soil": "{crop} ಗಾಗಿ ಮಣ್ಣನ್ನು ಸುಧಾರಿಸಲು ಎಕರೆಗೆ 2-3 ಟನ್ ಚೆನ್ನಾಗಿ ಕುಳುಕಿದ ಕಾಂಪೋಸ್ಟ್ ಹಾಕಿ, ಬೆಳೆ ಅವಶೇಷಗಳನ್ನು ಹೊಲದಲ್ಲೇ ಬಿಡಿ, ಮತ್ತು ಒಂದು ವಾರದೊಳಗೆ ಮಲ್ಚ್ ಮಾಡಿ. {humidity}% ತೇವಾಂಶದಲ್ಲಿ ಇದು ತೇವವನ್ನು ಕಾಪಾಡಿ ಸೂಕ್ಷ್ಮಜೀವ ಕ್ರಿಯೆಯನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ.",
        "disease": "{crop} ಯ ಎಲೆಗಳು ಹಳದಿಯಾಗುವುದು ಸಾಮಾನ್ಯವಾಗಿ ನೈಟ್ರೋಜನ್ ಕೊರತೆ, ಹೆಚ್ಚು ನೀರು, ಅಥವಾ ಕೀಟ ಒತ್ತಡವನ್ನು ಸೂಚಿಸುತ್ತದೆ. ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ಮೊದಲಿಗೆ ನೋಡಿ, ಹೆಚ್ಚುವರಿ ನೀರಾವರಿಯನ್ನು ಕಡಿಮೆ ಮಾಡಿ, 48 ಗಂಟೆಯಲ್ಲಿ ಪೌಷ್ಟಿಕ ತಿದ್ದುಪಡಿ ಮಾಡಿ.",
        "market": "{crop} ಗೆ ಮಂಡಿ ಬೆಲೆಗಳನ್ನು ವಾರಕ್ಕೆ ಎರಡು ಬಾರಿ ನೋಡಿ ಮತ್ತು ಒಂದೇ ಬಾರಿ ಮಾರಾಟ ಮಾಡುವ ಬದಲು 2-3 ಭಾಗಗಳಾಗಿ ಮಾರಾಟ ಮಾಡಿ. ಬೆಲೆ ಏರುತ್ತಿದ್ದರೆ 20-30% ಸಂಗ್ರಹವನ್ನು ಇಟ್ಟುಕೊಳ್ಳಿ, ಮತ್ತು ಕಟಾವಿನ ಮುನ್ನ ಕನಿಷ್ಠ ಗುರಿ ನಿಗದಿ ಮಾಡಿ.",
        "general": "ಬೆಳೆನ್ನು ಸಮಯಕ್ಕೆ ನೋಡಿಕೊಳ್ಳಿ: ಪ್ರತಿ 2-3 ದಿನಗಳಿಗೊಮ್ಮೆ ಹೊಲ ಪರಿಶೀಲಿಸಿ, ಮಣ್ಣಿನ ತೇವಾಂಶದ ಆಧಾರದಲ್ಲಿ ನೀರಾವರಿ ಮಾಡಿ, ಮತ್ತು 48 ಗಂಟೆಯೊಳಗೆ ಪೌಷ್ಟಿಕ ಒತ್ತಡವನ್ನು ಸರಿಪಡಿಸಿ. ಇದರಿಂದ ಇಳುವರಿ ಹೆಚ್ಚಾಗಿ ಸ್ಥಿರವಾಗಿರುತ್ತದೆ.",
        "fallback": "{crop} ಗಾಗಿ ಇಂದಿನ ಹವಾಮಾನದಿಂದ ಆರಂಭಿಸಿ: ತಾಪಮಾನ ಸುಮಾರು {temp}°C ಮತ್ತು ಮಳೆ ಸಾಧ್ಯತೆ {rain_prob}%. ಪ್ರಶ್ನೆ ಬೆಳೆ, ಮಣ್ಣು, ನೀರಾವರಿ, ಗೊಬ್ಬರ, ಬೆಳೆ ಚಕ್ರ, ರೋಗ, ಅಥವಾ ಮಾರುಕಟ್ಟೆ ಬಗ್ಗೆ ಇದ್ದರೆ, ಅದನ್ನು ಇನ್ನಷ್ಟು ಸ್ಪಷ್ಟಪಡಿಸಬಹುದು.",
        "timeout": "ಚಾಟ್ ವಿನಂತಿ ಸಮಯ ಮೀರಿದೆ. ದಯವಿಟ್ಟು ಚಿಕ್ಕ ಪ್ರಶ್ನೆ ಕೇಳಿ.",
        "prompt": "ಕನ್ನಡದಲ್ಲೇ ಉತ್ತರಿಸಿ.",
        "domain_error": "ನಾನು ಅಗ್ರಿಸೆನ್ ಕೃಷಿ ಸಹಾಯಕ. ದಯವಿಟ್ಟು ಇವುಗಳಿಗೆ ಸಂಬಂಧಿಸಿದ ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ:\n• ಬೆಳೆಗಳು\n• ಮಣ್ಣು\n• ನೀರಾವರಿ\n• ರಸಗೊಬ್ಬರಗಳು\n• ರೋಗಗಳು\n• ಹವಾಮಾನ\n• ಮಾರುಕಟ್ಟೆ ಪ್ರವೃತ್ತಿಗಳು\n• ಕೃಷಿ ಪದ್ಧತಿಗಳು",
    },
    "ml": {
        "crop_recommendation": "{crop} ഈ വയലിന് ഏറ്റവും നല്ല പൊരുത്തം. ശക്തമായ സൂചനകൾ {top}. താപനില ഏകദേശം {temp}°C ഉം മഴയുടെ സാധ്യത {rain_prob}% ഉം ആയാൽ, 3-5 ദിവസത്തിനകം വിതച്ച് ആദ്യ 2 ആഴ്ച ഈർപ്പം സ്ഥിരമായി നിലനിർത്തുക.",
        "crop_rotation": "{crop} നു ശേഷം ചെറുപയർ അല്ലെങ്കിൽ കടുക്, തുടർന്ന് അടുത്ത സീസണിൽ ഒരു ധാന്യ വിള. ഇതോടെ കീടചക്രം തകരും, നൈട്രജൻ തുലനം മെച്ചപ്പെടും, മണ്ണിന്റെ ഘടന ആരോഗ്യകരമായി തുടരും.",
        "irrigation_low": "മഴ സാധ്യത {rain_prob}% ആയതിനാൽ 2-3 ദിവസത്തിലൊരിക്കൽ ജലസേചനം ചെയ്യുക. ഓരോ തവണയും 25-35 മില്ലീമീറ്റർ വെള്ളം നൽകുക, രാവിലേ നേരത്തെ വെള്ളമിടുക, മേൽമണ്ണിലെ ഈർപ്പം ദിവസേന പരിശോധിക്കുക.",
        "irrigation_high": "മഴ സാധ്യത {rain_prob}% ആയതിനാൽ വെള്ളമിടൽ കുറച്ച് വയ്ക്കുക. 4-5 ദിവസത്തിലൊരിക്കൽ ഒരു പരിപാലന ജലസേചനം നടത്തുക, മഴയ്ക്ക് ശേഷം 24 മണിക്കൂർ വെള്ളമിടരുത്.",
        "weather_summary": "കാലാവസ്ഥാ ചുരുക്കം: താപനില ഏകദേശം {temp}°C, മഴ സാധ്യത {rain_prob}%.",
        "fertilizer": "{crop} ന് വളം 3 ഘട്ടങ്ങളിലായി നൽകുക: വിതച്ചപ്പോൾ 40%, 20-25 ദിവസത്തിന് ശേഷം 30%, പൂക്കുന്നതിന് മുമ്പ് 30%. ഏക്കറിന് 2-3 ടൺ കമ്പോസ്റ്റ് ചേർക്കുക, നൽകിയതിന് 12 മണിക്കൂറിനകം ജലസേചനം ചെയ്യുക.",
        "soil": "{crop} ന് മണ്ണ് മെച്ചപ്പെടുത്താൻ ഏക്കറിന് 2-3 ടൺ നന്നായി കുഴഞ്ഞ കമ്പോസ്റ്റ് ചേർക്കുക, വിള അവശിഷ്ടങ്ങൾ വയലിൽ വിടുക, ഒരു ആഴ്ചയ്ക്കകം മൾച്ച് ചെയ്യുക. {humidity}% ഈർപ്പത്തിൽ ഇത് ഈർപ്പം നിലനിർത്തുകയും സൂക്ഷ്മജീവ പ്രവർത്തനം വർധിപ്പിക്കുകയും ചെയ്യും.",
        "disease": "{crop} ന്റെ ഇലകൾ മഞ്ഞയാകുന്നത് സാധാരണയായി നൈട്രജൻ കുറവ്, അധിക ജലസേചനം, അല്ലെങ്കിൽ കീട സമ്മർദ്ദം സൂചിപ്പിക്കുന്നു. താഴത്തെ ഇലകൾ ആദ്യം പരിശോധിക്കുക, അധിക ജലസേചനം കുറയ്ക്കുക, 48 മണിക്കൂറിനകം പോഷക തിരുത്തൽ ചെയ്യുക.",
        "market": "{crop} ന് മണ്ടി വിലകൾ ആഴ്ചയിൽ രണ്ടുതവണ നോക്കുക, ഒറ്റത്തവണ വിൽക്കുന്നതിന് പകരം 2-3 ഭാഗങ്ങളായി വിൽക്കുക. വില ഉയരുന്നുവെങ്കിൽ 20-30% സ്റ്റോക്ക് സൂക്ഷിക്കുക, വിളവെടുപ്പിന് മുൻപ് കുറഞ്ഞ ലക്ഷ്യം നിശ്ചയിക്കുക.",
        "general": "വിളയെ സമയത്ത് ശ്രദ്ധിക്കുക: ഓരോ 2-3 ദിവസത്തിലും വയൽ പരിശോധിക്കുക, മണ്ണിന്റെ ഈർപ്പത്തിന് അനുസരിച്ച് ജലസേചനം ചെയ്യുക, 48 മണിക്കൂറിനകം പോഷക സമ്മർദ്ദം ശരിയാക്കുക. ഇതോടെ വിളവ് കൂടുതൽ സ്ഥിരതയോടെ ലഭിക്കും.",
        "fallback": "{crop} ന് ഇപ്പോഴത്തെ കാലാവസ്ഥയിൽ തുടങ്ങുക: താപനില ഏകദേശം {temp}°C, മഴ സാധ്യത {rain_prob}%. ചോദ്യം വിള, മണ്ണ്, ജലസേചനം, വളം, വിളചക്രം, രോഗം, അല്ലെങ്കിൽ വിപണി സംബന്ധിച്ചതാണെങ്കിൽ, അത് കൂടുതൽ വ്യക്തമാക്കാം.",
        "timeout": "ചാറ്റ് അഭ്യർത്ഥന സമയാവധി കഴിഞ്ഞു. ദയവായി ചെറിയ ചോദ്യം ചോദിക്കുക.",
        "prompt": "മലയാളത്തിൽ മാത്രം മറുപടി നൽകുക.",
        "domain_error": "ഞാൻ അഗ്രിസെന്റെ കാർഷിക സഹായിയാണ്. ദയവായി ഇവയുമായി ബന്ധപ്പെട്ട ചോദ്യങ്ങൾ ചോദിക്കുക:\n• വിളകൾ\n• മണ്ണ്\n• ജലസേചനം\n• വളങ്ങൾ\n• രോഗങ്ങൾ\n• കാലാവസ്ഥ\n• വിപണി പ്രവണതകൾ\n• കൃഷി രീതികൾ",
    },
}


def normalize_language(language: str | None) -> str:
    normalized = str(language or "en").strip().lower()
    return normalized if normalized in SUPPORTED_LANGUAGES else "en"


def get_language_templates(language: str | None) -> dict:
    return RESPONSE_TEMPLATES.get(normalize_language(language), RESPONSE_TEMPLATES["en"])


INTENT_KEYWORDS = {
    "en": {
        "irrigation": ["irrigate", "irrigation advice", "need irrigation", "water advice", "watering schedule", "how much water"],
        "market_price": ["mandi", "market price trends", "market price", "market trends", "price trend", "mandi price"],
        "crop_rotation": ["rotation", "crop rotation ideas", "crop rotation", "rotation ideas", "rotation advice", "rotation plan"],
        "intercropping": ["intercrop", "intercropping", "intercropping suggestions", "mixed cropping", "companion crop"],
        "fertilizer": ["fertilize", "fertilizer for rice", "fertilizer", "fertilizer advice", "npk", "urea"],
        "weather": ["weather", "weekly weather forecast", "forecast", "rain", "temperature"],
        "disease": ["pest", "disease", "pest", "yellow leaves", "leaf spots", "blight", "wilt"],
        "low_rainfall_crops": ["low rainfall", "low rainfall crops", "drought resistant crops", "dryland crops", "less water crops"],
        "high_profit_crops": ["profit", "high profit crops", "profitable crops", "best profit crops", "high income crops"],
        "crop_recommendation": ["recommend", "why this crop", "which crop", "best crop", "recommend crop", "suitable crop"],
    },
    "hi": {
        "irrigation": ["सिंचाई सलाह", "सिंचाई", "पानी", "पानी कब दें"],
        "market_price": ["बाज़ार मूल्य रुझान", "बाज़ार मूल्य", "मंडी भाव", "मंडी", "बाजार"],
        "crop_rotation": ["फसल चक्र विचार", "फसल चक्र", "फसल rotation", "rotation"],
        "intercropping": ["अंतरफसल", "अंतरफसल सुझाव", "मिश्रित खेती", "सह फसल"],
        "fertilizer": ["धान के लिए उर्वरक", "उर्वरक", "खाद", "एनपीके", "यूरिया"],
        "weather": ["मौसम", "साप्ताहिक मौसम पूर्वानुमान", "वर्षा", "तापमान"],
        "disease": ["रोग", "कीट", "पीली पत्तियाँ", "पत्तों पर धब्बे", "झुलसा", "मुरझाना"],
        "low_rainfall_crops": ["कम वर्षा वाली फसलें", "कम पानी वाली फसलें", "सूखा सहनशील फसलें"],
        "high_profit_crops": ["अधिक लाभ वाली फसलें", "लाभकारी फसलें", "उच्च आय फसलें"],
        "crop_recommendation": ["कौन सी फसल", "कौन सी फसल लगाऊँ", "सबसे अच्छी फसल", "सलाह दें"],
    },
    "te": {
        "irrigation": ["నీటిపారుదల సూచన", "నీటిపారుదల", "నీరు", "నీరు ఎంత"],
        "market_price": ["మార్కెట్ ధర ధోరణులు", "మార్కెట్ ధర", "మండీ ధర", "ధర ధోరణి"],
        "crop_rotation": ["పంట మార్పిడి ఆలోచనలు", "పంట మార్పిడి", "rotation"],
        "intercropping": ["ఇంటర్‌క్రాపింగ్", "ఇంటర్‌క్రాపింగ్ సూచనలు", "మిశ్రమ సాగు", "సహ పంట"],
        "fertilizer": ["వరికోసం ఎరువులు", "ఎరువు", "పోషకాలు", "ఎన్‌పీకే", "యూరియా"],
        "weather": ["వాతావరణం", "వారం వారీ వాతావరణ అంచనా", "వర్షం", "ఉష్ణోగ్రత"],
        "disease": ["రోగం", "పురుగు", "పసుపు ఆకులు", "ఆకు మచ్చలు", "బ్లైట్", "విల్ట్"],
        "low_rainfall_crops": ["తక్కువ వర్షపాతం పంటలు", "తక్కువ నీరు అవసరమైన పంటలు"],
        "high_profit_crops": ["అధిక లాభ పంటలు", "లాభదాయక పంటలు", "అధిక ఆదాయ పంటలు"],
        "crop_recommendation": ["ఏ పంట", "ఏ పంట విత్తాలి", "ఉత్తమ పంట", "సలహా"],
    },
    "ta": {
        "irrigation": ["நீர்ப்பாசன ஆலோசனை", "நீர்ப்பாசனம்", "தண்ணீர்", "எப்போது பாசனம்"],
        "market_price": ["சந்தை விலை போக்குகள்", "சந்தை விலை", "மண்டி விலை", "விலை போக்கு"],
        "crop_rotation": ["பயிர் சுழற்சி யோசனைகள்", "பயிர் சுழற்சி", "rotation"],
        "intercropping": ["இடைப்பயிர்", "இடைப்பயிர் பரிந்துரைகள்", "கலப்பு சாகுபடி", "துணை பயிர்"],
        "fertilizer": ["நெல்லுக்கான உரம்", "உரம்", "ஊட்டச்சத்து", "என்பிகே", "யூரியா"],
        "weather": ["வானிலை", "வாராந்திர வானிலை முன்னறிவிப்பு", "மழை", "வெப்பநிலை"],
        "disease": ["நோய்", "பூச்சி", "மஞ்சள் இலைகள்", "இலை கறைகள்", "blight", "wilt"],
        "low_rainfall_crops": ["குறைந்த மழை பயிர்கள்", "குறைந்த நீர் பயிர்கள்"],
        "high_profit_crops": ["அதிக லாப பயிர்கள்", "லாபகரமான பயிர்கள்"],
        "crop_recommendation": ["எந்த பயிர்", "எந்த பயிர் பயிரிட வேண்டும்", "சிறந்த பயிர்", "பரிந்துரை"],
    },
    "kn": {
        "irrigation": ["ನೀರಾವರಿ ಸಲಹೆ", "ನೀರಾವರಿ", "ನೀರು", "ಎಷ್ಟು ನೀರು"],
        "market_price": ["ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಧೋರಣೆಗಳು", "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ", "ಮಂಡಿ ಬೆಲೆ", "ಬೆಲೆ ಧೋರಣೆ"],
        "crop_rotation": ["ಬೆಳೆ ಪರಿವರ್ತನೆ ಆಲೋಚನೆಗಳು", "ಬೆಳೆ ಪರಿವರ್ತನೆ", "rotation"],
        "intercropping": ["ಅಂತರಬೆಳೆ", "ಅಂತರಬೆಳೆ ಸಲಹೆಗಳು", "ಮಿಶ್ರ ಬೆಳೆ", "ಸಹ ಬೆಳೆ"],
        "fertilizer": ["ಅಕ್ಕಿಗೆ ರಸಗೊಬ್ಬರ", "ರಸಗೊಬ್ಬರ", "ಪೋಷಕಾಂಶ", "ಎನ್‌ಪಿಕೆ", "ಯೂರಿಯಾ"],
        "weather": ["ಹವಾಮಾನ", "ವಾರದ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ", "ಮಳೆ", "ತಾಪಮಾನ"],
        "disease": ["ರೋಗ", "ಕೀಟ", "ಹಳದಿ ಎಲೆಗಳು", "ಆಕೆಯ ಮೇಲಿನ ಚುಕ್ಕೆಗಳು", "blight", "wilt"],
        "low_rainfall_crops": ["ಕಡಿಮೆ ಮಳೆ ಬೆಳೆಗಳು", "ಕಡಿಮೆ ನೀರು ಬೆಳೆಗಳು"],
        "high_profit_crops": ["ಹೆಚ್ಚು ಲಾಭ ಬೆಳೆಗಳು", "ಲಾಭದಾಯಕ ಬೆಳೆಗಳು"],
        "crop_recommendation": ["ಯಾವ ಬೆಳೆ", "ಯಾವ ಬೆಳೆ ಬೆಳೆಸಬೇಕು", "ಉತ್ತಮ ಬೆಳೆ", "ಸಲಹೆ"],
    },
    "ml": {
        "irrigation": ["ജലസേചന ഉപദേശം", "ജലസേചനം", "വെള്ളം", "എത്ര വെള്ളം"],
        "market_price": ["വിപണി വില പ്രവണതകൾ", "വിപണി വില", "മണ്ടി വില", "വില പ്രവണതി"],
        "crop_rotation": ["വിള പരിവർത്തന ആശയങ്ങൾ", "വിള പരിവർത്തനം", "rotation"],
        "intercropping": ["ഇടവിള", "ഇടവിള നിർദ്ദേശങ്ങൾ", "മിശ്രിത കൃഷി", "സഹവിള"],
        "fertilizer": ["നെല്ലിനുള്ള വളം", "വളം", "പോഷകങ്ങൾ", "എൻപികെ", "യൂരിയ"],
        "weather": ["കാലാവസ്ഥ", "ആഴ്ചതിരഞ്ഞ കാലാവസ്ഥ പ്രവചനം", "മഴ", "താപനില"],
        "disease": ["രോഗം", "കീടം", "മഞ്ഞ ഇലകൾ", "ഇല പാടുകൾ", "blight", "wilt"],
        "low_rainfall_crops": ["കുറഞ്ഞ മഴക്കുള്ള വിളകൾ", "കുറഞ്ഞ വെള്ളം വിളകൾ"],
        "high_profit_crops": ["ഉയർന്ന ലാഭ വിളകൾ", "ലാഭകരമായ വിളകൾ"],
        "crop_recommendation": ["ഏത് വിള", "ഏത് വിള നട്ടുക", "മികച്ച വിള", "ഉപദേശം"],
    },
}


INTENT_LOCAL_RESPONSES = {
    "low_rainfall_crops": {
        "en": "For low rainfall areas, try millet, sorghum, chickpea, groundnut, and pearl millet.",
        "hi": "कम वर्षा वाले क्षेत्रों में बाजरा, ज्वार, चना, मूंगफली और कंगनी जैसी कम पानी वाली फसलें बेहतर रहती हैं।",
        "te": "తక్కువ వర్షపాతం ప్రాంతాల్లో జొన్న, సజ్జ, శనగ, వేరుశనగ, మరియు చిరుధాన్యాలు మంచివి.",
        "ta": "குறைந்த மழை பகுதிகளில் கேழ்வரகு, சோளம், கொண்டைக்கடலை, நிலக்கடலை, மற்றும் சிறுதானியங்கள் நல்லவை.",
        "kn": "ಕಡಿಮೆ ಮಳೆಯ ಪ್ರದೇಶಗಳಿಗೆ ಜೋಳ, ಸಜ್ಜೆ, ಕಡಲೆ, ಶೇಂಗಾ ಮತ್ತು ಸಣ್ಣ ಧಾನ್ಯಗಳು ಸೂಕ್ತ.",
        "ml": "കുറഞ്ഞ മഴയുള്ള പ്രദേശങ്ങളിൽ ചെറുധാന്യങ്ങൾ, ചോളം, ചെറുപയർ, നിലക്കടല എന്നിവ നല്ല തെരഞ്ഞെടുപ്പാണ്.",
    },
    "intercropping": {
        "en": "For intercropping, pair the main crop with a short-duration legume or a fast-return companion crop.",
        "hi": "अंतरफसल के लिए मुख्य फसल के साथ कम अवधि वाली दलहन या जल्दी लाभ देने वाली सह-फसल लगाएं।",
        "te": "ఇంటర్‌క్రాపింగ్ కోసం ప్రధాన పంటతో పాటు తక్కువ కాలపు పప్పు లేదా వేగవంతమైన సహ పంటను ఉంచండి.",
        "ta": "இடைப்பயிருக்கு முதன்மைப் பயிருடன் குறுகிய கால பலகனி அல்லது விரைவான வருமானம் தரும் துணைப் பயிரை சேர்க்கவும்.",
        "kn": "ಅಂತರಬೆಳೆಗೆ ಮುಖ್ಯ ಬೆಳೆಯ ಜೊತೆಗೆ ಚಿಕ್ಕ ಅವಧಿಯ ದಾಳ್ ಅಥವಾ ವೇಗವಾದ ಆದಾಯದ ಸಹಬೆಳೆ ಸೇರಿಸಿ.",
        "ml": "ഇടവിളയ്ക്ക് പ്രധാന വിളയോടൊപ്പം ചുരുങ്ങിയ കാലയളവുള്ള പയർവിളയോ വേഗത്തിൽ വരുമാനം തരുന്ന സഹവിളയോ ചേർക്കുക.",
    },
    "weather": {
        "en": "Current weather data suggests steady farm conditions. Review rainfall, humidity, and temperature before planning irrigation.",
        "hi": "वर्तमान मौसम डेटा खेत की स्थिति को स्थिर दिखाता है। सिंचाई की योजना से पहले वर्षा, नमी और तापमान देखें।",
        "te": "ప్రస్తుత వాతావరణ డేటా స్థిరమైన పొల పరిస్థితులను సూచిస్తోంది. నీటిపారుదల ప్రణాళికకు ముందు వర్షపాతం, తేమ, మరియు ఉష్ణోగ్రతను చూడండి.",
        "ta": "தற்போதைய வானிலை தரவு நிலையான வயல் சூழலை காட்டுகிறது. பாசன திட்டத்திற்கு முன் மழை, ஈரப்பதம், மற்றும் வெப்பநிலையை பாருங்கள்.",
        "kn": "ಪ್ರಸ್ತುತ ಹವಾಮಾನ ದತ್ತಾಂಶವು ಸ್ಥಿರ ಹೊಲ ಪರಿಸ್ಥಿತಿಗಳನ್ನು ಸೂಚಿಸುತ್ತದೆ. ನೀರಾವರಿ ಯೋಜಿಸುವ ಮೊದಲು ಮಳೆ, ತೇವಾಂಶ, ಮತ್ತು ತಾಪಮಾನವನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "ml": "നിലവിലെ കാലാവസ്ഥാ ഡാറ്റ സ്ഥിരമായ കൃഷിസ്ഥിതി കാണിക്കുന്നു. ജലസേചനം പദ്ധതിയിടുന്നതിന് മുമ്പ് മഴ, ഈർപ്പം, താപനില എന്നിവ പരിശോധിക്കുക.",
    },
    "high_profit_crops": {
        "en": "For higher profit, focus on the strongest market-supported crops from your prediction and compare them with local price trends.",
        "hi": "अधिक लाभ के लिए अपनी भविष्यवाणी में सबसे मजबूत बाज़ार समर्थित फसलों पर ध्यान दें और उन्हें स्थानीय मूल्य रुझानों से मिलाएं।",
        "te": "అధిక లాభం కోసం మీ ప్రిడిక్షన్‌లో ఉన్న బలమైన మార్కెట్-సమర్థిత పంటలపై దృష్టి పెట్టి, వాటిని స్థానిక ధర ధోరణులతో పోల్చండి.",
        "ta": "அதிக லாபத்திற்காக, உங்கள் கணிப்பில் வலுவான சந்தை ஆதரவு கொண்ட பயிர்களை கவனம் செய்து, அவற்றை உள்ளூர் விலை போக்குகளுடன் ஒப்பிடுங்கள்.",
        "kn": "ಹೆಚ್ಚು ಲಾಭಕ್ಕಾಗಿ, ನಿಮ್ಮ ಭವಿಷ್ಯವಾಣಿಯಲ್ಲಿನ ಬಲವಾದ ಮಾರುಕಟ್ಟೆ-ಬೆಂಬಲಿತ ಬೆಳೆಗಳ ಮೇಲೆ ಗಮನ ನೀಡಿ ಮತ್ತು ಅವುಗಳನ್ನು ಸ್ಥಳೀಯ ಬೆಲೆ ಧೋರಣೆಗಳೊಂದಿಗೆ ಹೋಲಿಸಿ.",
        "ml": "കൂടുതൽ ലാഭത്തിനായി, നിങ്ങളുടെ പ്രവചനത്തിലെ മികച്ച വിപണി-പിന്തുണയുള്ള വിളകളിൽ ശ്രദ്ധ കേന്ദ്രീകരിച്ച് അവയെ പ്രാദേശിക വില പ്രവണതകളുമായി താരതമ്യം ചെയ്യുക.",
    },
}


class ChatEngine:
    @staticmethod
    def _normalize_context(context: dict):
        context = context or {}
        prediction = context.get("prediction", {}) if isinstance(context.get("prediction", {}), dict) else {}
        weather = context.get("weather", {}) if isinstance(context.get("weather", {}), dict) else {}
        forecast = context.get("forecast", {}) if isinstance(context.get("forecast", {}), dict) else {}
        return prediction, weather, forecast

    @staticmethod
    def _extract_context_payload(context: dict, language: str):
        context = context or {}
        prediction, weather, forecast = ChatEngine._normalize_context(context)
        crop = context.get("crop") or prediction.get("predicted_crop") or prediction.get("top_prediction", {}).get("crop") or "this crop"
        state = context.get("state") or prediction.get("state") or context.get("location") or ""
        district = context.get("district") or prediction.get("district") or ""
        market_data = context.get("market_data") or prediction.get("market_data") or prediction.get("market") or {}
        irrigation_data = context.get("irrigation_data") or prediction.get("irrigation") or {}
        fertilizer_data = context.get("fertilizer_data") or prediction.get("fertilizer") or {}
        return {
            "crop": crop,
            "state": state,
            "district": district,
            "weather": weather,
            "prediction": prediction,
            "forecast": forecast,
            "market_data": market_data,
            "irrigation_data": irrigation_data,
            "fertilizer_data": fertilizer_data,
            "language": normalize_language(language),
        }

    @staticmethod
    def _clean_text(value: str) -> str:
        return re.sub(r"\s+", " ", (value or "").strip().lower())

    @staticmethod
    def _find_explicit_crop(message: str, prediction: dict) -> tuple[str, str]:
        crops = [
            "rice", "wheat", "maize", "cotton", "sugarcane", "soybean", "groundnut",
            "chickpea", "mustard", "millet", "barley", "lentil", "tomato", "potato",
            "onion", "cucumber", "watermelon", "paddy"
        ]
        message_lower = message.lower()
        for crop in crops:
            if re.search(rf"\b{re.escape(crop)}\b", message_lower):
                mapped = "Rice" if crop == "paddy" else crop.title()
                return mapped, "user"
        pred_crop = prediction.get("predicted_crop") or "this crop"
        return pred_crop, "prediction"

    @staticmethod
    def _intent_keywords():
        return {
            "crop_rotation": ["crop rotation", "rotation ideas", "rotation advice", "rotation plan"],
            "crop_recommendation": ["low rainfall crops", "best crop", "which crop", "suitable crop", "recommend crop", "why this crop"],
            "fertilizer_advice": ["fertilizer for", "fertilizer advice", "how much fertilizer", "fertilizer dose", "npk for", "urea for"],
            "irrigation_advice": ["irrigation advice", "need irrigation", "water advice", "watering schedule", "irrigation tips", "how much water"],
            "disease_diagnosis": ["yellow leaves", "leaves turning yellow", "leaf spots", "blight", "wilt", "pest attack", "disease", "pest", "infection", "fungus"],
            "market_trends": ["market price trends", "market price", "market trends", "price trend", "mandi price"],
            "soil_improvement": ["improve soil", "soil improvement", "soil health", "soil fertility", "soil nutrient", "compost"],
            "general_farming": ["farming", "agriculture", "yield", "farming tips", "best practice"],
        }

    @classmethod
    def _detect_intent(cls, message: str, language: str = "en"):
        msg = cls._clean_text(message)
        language = normalize_language(language)
        matched = []

        intent_priority = [
            "low_rainfall_crops",
            "high_profit_crops",
            "irrigation",
            "market_price",
            "crop_rotation",
            "intercropping",
            "fertilizer",
            "weather",
            "disease",
            "crop_recommendation",
        ]

        for intent in intent_priority:
            keywords = INTENT_KEYWORDS.get(language, {}).get(intent, []) + INTENT_KEYWORDS["en"].get(intent, [])
            for keyword in keywords:
                keyword_normalized = cls._clean_text(keyword)
                if keyword_normalized and keyword_normalized in msg:
                    matched.append(keyword)
                    return intent, matched

        if any(word in msg for word in ["recommend", "suggest", "suitable", "best crop"]):
            return "crop_recommendation", ["recommend/suggest/suitable/best crop"]

        # Level 3: Non-Agri Detection (Simple heuristic for demo, LLM will refine)
        agri_root_keywords = [
            "crop", "soil", "water", "farm", "market", "price", "disease", "pest", 
            "fertilizer", "weather", "rain", "yield", "seed", "irrigate", "plant", 
            "sow", "harvest", "rice", "wheat", "maize", "cotton", "mandi", "profit"
        ]
        if not any(k in msg for k in agri_root_keywords) and len(msg.split()) > 3:
             return "non_agriculture", []

        return "unknown", matched

    @staticmethod
    def _is_strict_follow_up(message: str) -> bool:
        msg = message.strip().lower()
        vague_words = ["which", "why", "how", "what about that", "explain more"]
        return len(msg.split()) < 5 and any(word in msg for word in vague_words)

    @classmethod
    def _choose_variant(cls, intent: str, variants: list[str]) -> str:
        if not variants:
            return ""

        idx = sum(ord(ch) for ch in str(intent)) % len(variants)
        return variants[idx]

    @staticmethod
    def _is_generic_response(text: str) -> bool:
        generic_phrases = [
            "soil suitability",
            "seasonal alignment",
            "feature-impact signals",
            "please ask questions related",
            "unable to fetch ai-generated answer",
            "i could not fetch",
        ]
        return len(text.split()) < 20 or any(phrase in text.lower() for phrase in generic_phrases)

    @staticmethod
    def _build_intent_prompt(intent: str, context: dict, language: str, message: str) -> str:
        language_name = SUPPORTED_LANGUAGES.get(normalize_language(language), "English")
        serialized_weather = json.dumps(context.get("weather", {}), ensure_ascii=False)
        serialized_market = json.dumps(context.get("market_data", {}), ensure_ascii=False)
        serialized_irrigation = json.dumps(context.get("irrigation_data", {}), ensure_ascii=False)
        serialized_fertilizer = json.dumps(context.get("fertilizer_data", {}), ensure_ascii=False)
        serialized_prediction = json.dumps(context.get("prediction", {}), ensure_ascii=False)
        serialized_forecast = json.dumps(context.get("forecast", {}), ensure_ascii=False)

        rag_context = rag_service.get_context_string(message)

        return (
            "You are AgriSen's agricultural assistant. "
            f"Respond only in {language_name}. "
            f"Answer the intent '{intent}' directly and avoid generic crop-weather fallback text. "
            "Use the supplied context and agricultural knowledge to give a practical farmer-facing response. "
            f"Crop Context: {context.get('crop', '')}. State: {context.get('state', '')}. District: {context.get('district', '')}. "
            f"Weather: {serialized_weather}. Market data: {serialized_market}. Irrigation data: {serialized_irrigation}. "
            f"Fertilizer data: {serialized_fertilizer}. Forecast: {serialized_forecast}. Prediction: {serialized_prediction}. "
            f"\n{rag_context}\n"
            f"User message: {message}. "
            "Be concise, specific, and context-aware."
        )

    @staticmethod
    def _get_factor_label(language: str, key: str) -> str:
        return FACTOR_LABELS.get(language, FACTOR_LABELS["en"]).get(key, key.replace("_", " ").title())

    @staticmethod
    def _format_top_factors(language: str, crop_factors: list[tuple[str, int]]) -> str:
        labels = [f"{ChatEngine._get_factor_label(language, key)} ({score}%)" for key, score in crop_factors[:2]]
        return ", ".join(labels) if labels else ChatEngine._get_factor_label(language, "soil_match")

    @staticmethod
    def get_timeout_message(language: str = "en") -> str:
        return get_language_templates(language)["timeout"]

    @staticmethod
    async def _huggingface_fallback(prompt: str, language: str) -> str:
        hf_api_key = os.getenv("HF_API_KEY")
        api_url = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"
        headers = {"Authorization": f"Bearer {hf_api_key}"}
        templates = get_language_templates(language)
        payload = {
            "inputs": (
                "You are an agricultural expert. Answer clearly, practically, and specifically for farmers.\n"
                f"{templates['prompt']}\n"
                f"{prompt}"
            )
        }

        timeout = httpx.Timeout(7.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(api_url, headers=headers, json=payload)

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and result and "generated_text" in result[0]:
                return result[0]["generated_text"]
            return str(result)

        raise RuntimeError(f"HuggingFace request failed with status {response.status_code}")

    @classmethod
    async def _fallback_response(cls, message: str, intent: str, crop: str, weather: dict, prediction: dict, language: str, context: dict = None) -> str:
        context = context or {}
        prompt = cls._build_intent_prompt(
            intent=intent,
            context={
                "crop": crop,
                "state": context.get("state", ""),
                "district": context.get("district", ""),
                "weather": weather,
                "prediction": prediction,
                "forecast": context.get("forecast", {}),
                "market_data": context.get("market_data", {}),
                "irrigation_data": context.get("irrigation_data", {}),
                "fertilizer_data": context.get("fertilizer_data", {}),
            },
            language=language,
            message=message,
        )
        try:
            llm_text = await cls._huggingface_fallback(prompt, language)
            if cls._is_generic_response(llm_text):
                raise RuntimeError("Generic HuggingFace response")
            return llm_text
        except Exception:
            if intent in INTENT_LOCAL_RESPONSES:
                return INTENT_LOCAL_RESPONSES[intent].get(normalize_language(language), INTENT_LOCAL_RESPONSES[intent]["en"])
            return cls._rule_based_response(
                intent=intent,
                crop=crop,
                weather=weather,
                prediction=prediction,
                message=message,
                language=language,
            )

    @classmethod
    def _rule_based_response(cls, intent: str, crop: str, weather: dict, prediction: dict, message: str, language: str = "en") -> str:
        templates = get_language_templates(language)
        temp = weather.get("temperature")
        rain_prob = weather.get("rainfall_probability", 0)
        humidity = weather.get("humidity")
        xai = prediction.get("xai_explanation", {}) if isinstance(prediction.get("xai_explanation", {}), dict) else {}
        crop_factors = []
        for k, v in xai.items():
            num = int(re.sub(r"[^0-9]", "", str(v)) or "0")
            crop_factors.append((k, num))
        crop_factors.sort(key=lambda item: item[1], reverse=True)
        top = cls._format_top_factors(normalize_language(language), crop_factors)

        if intent == "low_rainfall_crops":
            return INTENT_LOCAL_RESPONSES["low_rainfall_crops"].get(normalize_language(language), INTENT_LOCAL_RESPONSES["low_rainfall_crops"]["en"])

        if intent == "intercropping":
            companion = prediction.get("intercropping") or prediction.get("intercrop") or []
            companion_text = ", ".join(companion[:2]) if isinstance(companion, list) and companion else crop
            response = INTENT_LOCAL_RESPONSES["intercropping"].get(normalize_language(language), INTENT_LOCAL_RESPONSES["intercropping"]["en"])
            return f"{response} {companion_text}".strip()

        if intent == "weather":
            response = INTENT_LOCAL_RESPONSES["weather"].get(normalize_language(language), INTENT_LOCAL_RESPONSES["weather"]["en"])
            return f"{response} {templates['weather_summary'].format(temp=temp, rain_prob=rain_prob)}"

        if intent == "high_profit_crops":
            candidate_crops = []
            if isinstance(prediction.get("alternative_crops"), list):
                candidate_crops.extend([str(item) for item in prediction.get("alternative_crops", [])[:3]])
            if prediction.get("predicted_crop"):
                candidate_crops.insert(0, str(prediction.get("predicted_crop")))
            candidate_crops = [item for item in candidate_crops if item]
            candidate_text = ", ".join(dict.fromkeys(candidate_crops[:4])) or crop
            response = INTENT_LOCAL_RESPONSES["high_profit_crops"].get(normalize_language(language), INTENT_LOCAL_RESPONSES["high_profit_crops"]["en"])
            return f"{response} {candidate_text}."

        if intent == "crop_recommendation":
            return templates["crop_recommendation"].format(crop=crop, top=top, temp=temp, rain_prob=rain_prob)

        if intent == "irrigation_advice":
            if rain_prob < 30:
                return templates["irrigation_low"].format(rain_prob=rain_prob)
            return templates["irrigation_high"].format(rain_prob=rain_prob)

        if intent == "fertilizer_advice":
            return templates["fertilizer"].format(crop=crop)

        if intent == "soil_improvement":
            return templates["soil"].format(crop=crop, humidity=humidity)

        if intent == "crop_rotation":
            return templates["crop_rotation"].format(crop=crop)

        if intent == "disease_diagnosis":
            return templates["disease"].format(crop=crop)

        if intent in {"market_trends", "market_price"}:
            return templates["market"].format(crop=crop)

        if intent == "general_farming":
            return templates["general"]

        return templates["fallback"].format(crop=crop, temp=temp, rain_prob=rain_prob)

    @staticmethod
    def _extract_recent_topic(history: list) -> str:
        if not history:
            return "general_farming"
        return history[-1].get("intent") or "general_farming"

    @staticmethod
    def _matched_crop_source_log(crop_source: str):
        print("selected crop source:", crop_source)

    @staticmethod
    def _matched_keywords_log(matched_keywords: list[str]):
        print("matched keywords:", matched_keywords)

    @staticmethod
    def _selected_path_log(intent: str):
        print("selected response path:", intent)

    @classmethod
    async def _dispatch_intent_response(cls, intent: str, crop: str, weather: dict, prediction: dict, message: str, language: str, context_payload: dict):
        # Level 3: Non-Agriculture
        if intent == "non_agriculture":
            return get_language_templates(language).get("domain_error", get_language_templates("en")["domain_error"])

        # Level 1 & 2: Agriculture (Crop-specific or General)
        # All of these will now go through _fallback_response which uses RAG + Llama 3
        # These are categorized by intent but handled by the same robust generation pipeline
        return await cls._fallback_response(message, intent, crop, weather, prediction, language, context_payload)

    @staticmethod
    async def get_response(message: str, context: dict = None, language: str = "en"):
        try:
            language = normalize_language(language)
            context_payload = ChatEngine._extract_context_payload(context, language)
            prediction = context_payload["prediction"]
            weather = context_payload["weather"]
            forecast = context_payload["forecast"]
            conversation_state = context.get("conversation_state", {}) if isinstance(context, dict) else {}
            previous_intent = conversation_state.get("intent") if isinstance(conversation_state, dict) else None
            previous_context = conversation_state.get("context", {}) if isinstance(conversation_state, dict) else {}
            msg = ChatEngine._clean_text(message)
            intent, matched_keywords = ChatEngine._detect_intent(msg, language)
            is_followup = ChatEngine._is_strict_follow_up(msg)
            routed_intent = {
                "irrigation": "irrigation_advice",
                "fertilizer": "fertilizer_advice",
                "market_price": "market_trends",
                "disease": "disease_diagnosis",
            }.get(intent, intent)

            if intent == "unknown" and is_followup and previous_intent:
                intent = previous_intent
                routed_intent = {
                    "irrigation": "irrigation_advice",
                    "fertilizer": "fertilizer_advice",
                    "market_price": "market_trends",
                    "disease": "disease_diagnosis",
                }.get(intent, intent)


            crop, crop_source = ChatEngine._find_explicit_crop(message, prediction)
            if crop_source == "prediction" and intent in {"crop_recommendation", "irrigation_advice", "fertilizer_advice", "crop_rotation", "disease_diagnosis"}:
                crop = prediction.get("predicted_crop", crop)

            if is_followup and intent == previous_intent and previous_context:
                if not weather:
                    weather = previous_context.get("weather", {})
                if not prediction:
                    prediction = previous_context.get("prediction", {})

            print("CHATBOT INPUT:", message)
            print("detected intent:", intent)
            print("is_followup:", is_followup)
            print("matched keywords:", matched_keywords)
            ChatEngine._matched_crop_source_log(crop_source)
            print("CHATBOT WEATHER CONTEXT:", weather)
            print("CHATBOT PREDICTION CONTEXT:", prediction)
            print("CHATBOT MARKET CONTEXT:", context_payload.get("market_data", {}))
            print("CHATBOT IRRIGATION CONTEXT:", context_payload.get("irrigation_data", {}))
            print("CHATBOT FERTILIZER CONTEXT:", context_payload.get("fertilizer_data", {}))

            def build_output(text: str):
                output = {
                    "message": text,
                    "weather": weather if isinstance(weather, dict) else {},
                    "prediction": prediction if isinstance(prediction, dict) else {},
                    "response": text,
                }
                print("CHATBOT OUTPUT:", output)
                return output

            answer = await ChatEngine._dispatch_intent_response(
                intent=intent,
                crop=crop,
                weather=weather,
                prediction=prediction,
                message=message,
                language=language,
                context_payload=context_payload,
            )
            ChatEngine._selected_path_log(intent)
            return build_output(answer)

        except Exception as e:
            fallback_text = ChatEngine._rule_based_response("general_farming", "this crop", weather if isinstance(weather, dict) else {}, prediction if isinstance(prediction, dict) else {}, message, language)
            return {
                "message": fallback_text,
                "response": fallback_text,
                "weather": context.get("weather", {}) if isinstance(context, dict) else {},
                "prediction": context.get("prediction", {}) if isinstance(context, dict) else {},
            }
