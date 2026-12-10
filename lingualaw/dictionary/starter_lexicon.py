"""Curated starter Hindi <-> English lexicon (~155 essential words & survival phrases).

Provides immediate, high-accuracy offline dictionary coverage with Devanagari,
phonetic Romanization, IPA, part of speech, grammatical gender, English glosses,
and bilingual example sentences.
"""

from __future__ import annotations

from typing import Any


def _entry(
    word: str,
    roman: str,
    ipa: str,
    pos: str,
    gender: str,
    glosses: list[str],
    ex_hi: str,
    ex_roman: str,
    ex_en: str,
    alt_roman: str = "",
) -> dict[str, Any]:
    """Build a normalized starter lexicon entry."""
    ascii_parts = [roman.lower()]
    if alt_roman:
        ascii_parts.append(alt_roman.lower())
    # Also add simplified vowel-collapsed variant so 'pani' matches 'paani'
    collapsed = (
        roman.lower()
        .replace("aa", "a")
        .replace("ee", "i")
        .replace("oo", "u")
        .replace("ii", "i")
        .replace("uu", "u")
    )
    if collapsed not in ascii_parts:
        ascii_parts.append(collapsed)

    return {
        "source_lang": "hi",
        "target_lang": "en",
        "word": word,
        "roman": roman,
        "ascii_roman": " ".join(ascii_parts),
        "ipa": ipa,
        "pos": pos,
        "gender": gender,
        "glosses": glosses,
        "examples": [{"hi": ex_hi, "roman": ex_roman, "en": ex_en}],
        "origin": "core",
    }


STARTER_LEXICON: list[dict[str, Any]] = [
    # --- Pronouns & Question Words (20) ---
    _entry("मैं", "main", "/mɛ̃ː/", "pronoun", "n/a", ["I", "me"], "मैं हिंदी सीख रहा हूँ।", "main hindi seekh raha hoon.", "I am learning Hindi.", "mai"),
    _entry("आप", "aap", "/ɑːp/", "pronoun", "n/a", ["you (formal)", "you (polite)"], "आप कैसे हैं?", "aap kaise hain?", "How are you?", "ap"),
    _entry("तुम", "tum", "/t̪ʊm/", "pronoun", "n/a", ["you (informal)", "you (familiar)"], "तुम कहाँ जा रहे हो?", "tum kahan ja rahe ho?", "Where are you going?"),
    _entry("तू", "too", "/t̪uː/", "pronoun", "n/a", ["you (intimate)"], "तू मेरा सबसे अच्छा दोस्त है।", "too mera sabse achha dost hai.", "You are my best friend.", "tu"),
    _entry("हम", "hum", "/ɦəm/", "pronoun", "n/a", ["we", "us"], "हम भारत से हैं।", "hum bharat se hain.", "We are from India.", "ham"),
    _entry("वह", "vah", "/ʋəɦ/", "pronoun", "n/a", ["he", "she", "it", "that"], "वह मेरा दोस्त है।", "vah mera dost hai.", "He is my friend.", "woh wo"),
    _entry("यह", "yah", "/jəɦ/", "pronoun", "n/a", ["this", "he", "she", "it"], "यह मेरी किताब है।", "yah meri kitaab hai.", "This is my book.", "yeh ye"),
    _entry("वे", "ve", "/ʋeː/", "pronoun", "n/a", ["they", "those"], "वे स्कूल जा रहे हैं।", "ve school ja rahe hain.", "They are going to school.", "wo"),
    _entry("मेरा", "mera", "/meː.ɾɑː/", "pronoun", "m", ["my", "mine (masculine)"], "मेरा नाम ईथन है।", "mera naam Ethan hai.", "My name is Ethan."),
    _entry("मेरी", "meri", "/meː.ɾiː/", "pronoun", "f", ["my", "mine (feminine)"], "मेरी किताब मेज़ पर है।", "meri kitaab mez par hai.", "My book is on the table."),
    _entry("आपका", "aapka", "/ɑːp.kɑː/", "pronoun", "m", ["your (formal, masculine)"], "आपका नाम क्या है?", "aapka naam kya hai?", "What is your name?", "apka"),
    _entry("तुम्हारा", "tumhara", "/t̪ʊm.ɦɑː.ɾɑː/", "pronoun", "m", ["your (informal, masculine)"], "तुम्हारा घर कहाँ है?", "tumhara ghar kahan hai?", "Where is your house?"),
    _entry("हमारा", "hamara", "/ɦə.mɑː.ɾɑː/", "pronoun", "m", ["our", "ours"], "हमारा देश सुंदर है।", "hamara desh sundar hai.", "Our country is beautiful."),
    _entry("मुझे", "mujhe", "/mʊ.dʒʱeː/", "pronoun", "n/a", ["to me", "me"], "मुझे चाय पसंद है।", "mujhe chai pasand hai.", "I like tea."),
    _entry("क्या", "kya", "/kjɑː/", "pronoun", "n/a", ["what", "question particle"], "यह क्या है?", "yah kya hai?", "What is this?", "kyaa"),
    _entry("कौन", "kaun", "/kɔːn/", "pronoun", "n/a", ["who", "which"], "दरवाज़े पर कौन है?", "darwaze par kaun hai?", "Who is at the door?", "kon"),
    _entry("कहाँ", "kahan", "/kə.ɦɑ̃ː/", "adverb", "n/a", ["where"], "स्टेशन कहाँ है?", "station kahan hai?", "Where is the station?", "kahaan"),
    _entry("कब", "kab", "/kəb/", "adverb", "n/a", ["when"], "ट्रेन कब आएगी?", "train kab aayegi?", "When will the train arrive?"),
    _entry("क्यों", "kyon", "/kjõː/", "adverb", "n/a", ["why"], "आप क्यों हँस रहे हैं?", "aap kyon hans rahe hain?", "Why are you laughing?", "kyun"),
    _entry("कैसे", "kaise", "/kɛː.seː/", "adverb", "n/a", ["how"], "आप कैसे हैं?", "aap kaise hain?", "How are you?"),
    _entry("कितना", "kitna", "/kɪt̪.nɑː/", "adjective", "m", ["how much", "how many"], "यह कितना है?", "yah kitna hai?", "How much is this?"),

    # --- Essential Verbs (30) ---
    _entry("होना", "hona", "/ɦoː.nɑː/", "verb", "n/a", ["to be", "to happen", "to become"], "सब ठीक होना चाहिए।", "sab theek hona chahiye.", "Everything should be fine."),
    _entry("करना", "karna", "/kəɾ.nɑː/", "verb", "n/a", ["to do", "to make"], "मैं अपना काम करता हूँ।", "main apna kaam karta hoon.", "I do my work."),
    _entry("जाना", "jaana", "/dʒɑː.nɑː/", "verb", "n/a", ["to go"], "मैं बाज़ार जा रहा हूँ।", "main bazaar ja raha hoon.", "I am going to the market.", "jana"),
    _entry("आना", "aana", "/ɑː.nɑː/", "verb", "n/a", ["to come"], "कृपया अंदर आइए।", "kripya andar aaiye.", "Please come inside.", "ana"),
    _entry("खाना", "khaana", "/kʰɑː.nɑː/", "verb", "m", ["to eat", "food", "meal"], "हम रात का खाना खा रहे हैं।", "hum raat ka khaana kha rahe hain.", "We are eating dinner.", "khana"),
    _entry("पीना", "peena", "/piː.nɑː/", "verb", "n/a", ["to drink"], "मैं पानी पीता हूँ।", "main paani peeta hoon.", "I drink water.", "pina"),
    _entry("बोलना", "bolna", "/boːl.nɑː/", "verb", "n/a", ["to speak", "to say", "to talk"], "क्या आप हिंदी बोलते हैं?", "kya aap hindi bolte hain?", "Do you speak Hindi?"),
    _entry("सुनना", "sunna", "/sʊn.nɑː/", "verb", "n/a", ["to listen", "to hear"], "मेरी बात सुनिए।", "meri baat suniye.", "Please listen to me."),
    _entry("देखना", "dekhna", "/d̪eːkʰ.nɑː/", "verb", "n/a", ["to see", "to watch", "to look"], "मैं फिल्म देख रहा हूँ।", "main film dekh raha hoon.", "I am watching a movie."),
    _entry("पढ़ना", "padhna", "/pəɽʱ.nɑː/", "verb", "n/a", ["to read", "to study"], "वह किताब पढ़ती है।", "vah kitaab padhti hai.", "She reads a book.", "parhna"),
    _entry("लिखना", "likhna", "/lɪkʰ.nɑː/", "verb", "n/a", ["to write"], "अपना नाम यहाँ लिखिए।", "apna naam yahan likhiye.", "Please write your name here."),
    _entry("देना", "dena", "/d̪eː.nɑː/", "verb", "n/a", ["to give"], "मुझे एक गिलास पानी दीजिए।", "mujhe ek gilaas paani dijiye.", "Please give me a glass of water."),
    _entry("लेना", "lena", "/leː.nɑː/", "verb", "n/a", ["to take", "to buy"], "मैं यह किताब लूँगा।", "main yah kitaab loonga.", "I will take this book."),
    _entry("समझना", "samajhna", "/sə.mədʒʱ.nɑː/", "verb", "n/a", ["to understand"], "मैं आपकी बात समझ गया।", "main aapki baat samajh gaya.", "I understood what you said."),
    _entry("जानना", "jaanna", "/dʒɑːn.nɑː/", "verb", "n/a", ["to know (a person or fact)"], "मैं उन्हें जानता हूँ।", "main unhein jaanta hoon.", "I know them.", "janna"),
    _entry("चाहना", "chaahna", "/tʃɑːɦ.nɑː/", "verb", "n/a", ["to want", "to wish", "to love"], "मैं भारत जाना चाहता हूँ।", "main bharat jaana chahta hoon.", "I want to go to India.", "chahna"),
    _entry("चाहिए", "chahiye", "/tʃɑː.ɦɪ.jeː/", "verb", "n/a", ["needed", "should", "ought to"], "मुझे मदद चाहिए।", "mujhe madad chahiye.", "I need help."),
    _entry("रहना", "rahna", "/ɾəɦ.nɑː/", "verb", "n/a", ["to live", "to stay", "to remain"], "मैं दिल्ली में रहता हूँ।", "main dilli mein rahta hoon.", "I live in Delhi.", "rehna"),
    _entry("सोना", "sona", "/soː.nɑː/", "verb", "m", ["to sleep", "gold"], "बच्चा सो रहा है।", "bachcha so raha hai.", "The child is sleeping."),
    _entry("चलना", "chalna", "/tʃəl.nɑː/", "verb", "n/a", ["to walk", "to move", "to go"], "चलो बाज़ार चलते हैं।", "chalo bazaar chalte hain.", "Let's walk to the market."),
    _entry("खरीदना", "khareedna", "/kʰə.ɾiːd̪.nɑː/", "verb", "n/a", ["to buy", "to purchase"], "मैं फल खरीदना चाहता हूँ।", "main phal khareedna chahta hoon.", "I want to buy fruit.", "kharidna"),
    _entry("सीखना", "seekhna", "/siːkʰ.nɑː/", "verb", "n/a", ["to learn"], "मैं नई भाषा सीख रहा हूँ।", "main nayi bhasha seekh raha hoon.", "I am learning a new language.", "sikhna"),
    _entry("सिखाना", "sikhaana", "/sɪ.kʰɑː.nɑː/", "verb", "n/a", ["to teach"], "वह हिंदी सिखाती हैं।", "vah hindi sikhaati hain.", "She teaches Hindi.", "sikhana"),
    _entry("बैठना", "baithna", "/bɛːʈʰ.nɑː/", "verb", "n/a", ["to sit"], "कृपया यहाँ बैठिए।", "kripya yahan baithiye.", "Please sit here."),
    _entry("खुलना", "khulna", "/kʰʊl.nɑː/", "verb", "n/a", ["to open (intransitive)"], "दुकान नौ बजे खुलती है।", "dukaan nau baje khulti hai.", "The shop opens at nine o'clock."),
    _entry("खोलना", "kholna", "/kʰoːl.nɑː/", "verb", "n/a", ["to open (transitive)"], "कृपया दरवाज़ा खोलिए।", "kripya darwaza kholiye.", "Please open the door."),
    _entry("रुकना", "rukna", "/ɾʊk.nɑː/", "verb", "n/a", ["to stop", "to wait"], "यहाँ एक मिनट रुकिए।", "yahan ek minat rukiye.", "Please wait here a minute."),
    _entry("मिलना", "milna", "/mɪl.nɑː/", "verb", "n/a", ["to meet", "to receive", "to be found"], "आपसे मिलकर खुशी हुई।", "aapse milkar khushi hui.", "Nice to meet you."),
    _entry("सकना", "sakna", "/sək.nɑː/", "verb", "n/a", ["can", "to be able to"], "मैं हिंदी पढ़ सकता हूँ।", "main hindi padh sakta hoon.", "I can read Hindi."),
    _entry("पसंद करना", "pasand karna", "/pə.sənd̪ kəɾ.nɑː/", "verb", "n/a", ["to like"], "मैं संगीत पसंद करता हूँ।", "main sangeet pasand karta hoon.", "I like music."),

    # --- Core Nouns (52) ---
    _entry("पानी", "paani", "/pɑː.niː/", "noun", "m", ["water", "drinking water"], "मुझे ठंडा पानी चाहिए।", "mujhe thanda paani chahiye.", "I want cold water.", "pani"),
    _entry("चाय", "chai", "/tʃɑːj/", "noun", "f", ["tea", "chai"], "एक कप गर्म चाय दीजिए।", "ek cup garm chai dijiye.", "Please give me a cup of hot tea."),
    _entry("रोटी", "roti", "/ɾoː.ʈiː/", "noun", "f", ["flatbread", "bread", "roti"], "गरम रोटी बहुत अच्छी है।", "garam roti bahut achhi hai.", "The warm flatbread is very good."),
    _entry("चावल", "chaawal", "/tʃɑː.ʋəl/", "noun", "m", ["rice"], "दाल और चावल तैयार हैं।", "daal aur chaawal taiyaar hain.", "Lentils and rice are ready.", "chawal"),
    _entry("दूध", "doodh", "/d̪uːd̪ʱ/", "noun", "m", ["milk"], "बच्चा दूध पीता है।", "bachcha doodh peeta hai.", "The child drinks milk.", "dudh"),
    _entry("फल", "phal", "/pʰəl/", "noun", "m", ["fruit", "result"], "ताज़े फल सेहत के लिए अच्छे हैं।", "taaze phal sehat ke liye achhe hain.", "Fresh fruits are good for health."),
    _entry("सब्ज़ी", "sabzi", "/səb.ziː/", "noun", "f", ["vegetable", "cooked vegetable dish"], "बाज़ार से सब्ज़ी लाओ।", "bazaar se sabzi laao.", "Bring vegetables from the market."),
    _entry("नमक", "namak", "/nə.mək/", "noun", "m", ["salt"], "खाने में थोड़ा नमक है।", "khaane mein thoda namak hai.", "There is a little salt in the food."),
    _entry("घर", "ghar", "/ɡʱəɾ/", "noun", "m", ["house", "home"], "मेरा घर पास ही है।", "mera ghar paas hi hai.", "My house is nearby."),
    _entry("कमरा", "kamra", "/kəm.ɾɑː/", "noun", "m", ["room"], "यह कमरा बहुत साफ़ है।", "yah kamra bahut saaf hai.", "This room is very clean."),
    _entry("दरवाज़ा", "darwaza", "/d̪əɾ.ʋɑː.zɑː/", "noun", "m", ["door", "gate"], "दरवाज़ा बंद कर दीजिए।", "darwaza band kar dijiye.", "Please close the door."),
    _entry("किताब", "kitaab", "/kɪ.t̪ɑːb/", "noun", "f", ["book"], "यह किताब बहुत रोचक है।", "yah kitaab bahut rochak hai.", "This book is very interesting.", "kitab"),
    _entry("कलम", "kalam", "/kə.ləm/", "noun", "f", ["pen"], "मुझे एक कलम चाहिए।", "mujhe ek kalam chahiye.", "I need a pen."),
    _entry("नाम", "naam", "/nɑːm/", "noun", "m", ["name"], "आपका शुभ नाम क्या है?", "aapka shubh naam kya hai?", "What is your good name?", "nam"),
    _entry("दोस्त", "dost", "/d̪oːst̪/", "noun", "m", ["friend"], "वह मेरा पुराना दोस्त है।", "vah mera purana dost hai.", "He is my old friend."),
    _entry("परिवार", "parivaar", "/pə.ɾɪ.ʋɑːɾ/", "noun", "m", ["family"], "मेरा परिवार बड़ा है।", "mera parivaar bada hai.", "My family is large.", "parivar"),
    _entry("माँ", "maa", "/mɑ̃ː/", "noun", "f", ["mother", "mom"], "मेरी माँ बहुत अच्छा खाना बनाती हैं।", "meri maa bahut achha khaana banaati hain.", "My mother cooks very well.", "ma"),
    _entry("पिता", "pita", "/pɪ.t̪ɑː/", "noun", "m", ["father", "dad"], "मेरे पिता जी शिक्षक हैं।", "mere pita ji shikshak hain.", "My father is a teacher."),
    _entry("भाई", "bhai", "/bʱɑː.iː/", "noun", "m", ["brother"], "मेरा छोटा भाई छात्र है।", "mera chhota bhai chhatra hai.", "My younger brother is a student."),
    _entry("बहन", "bahan", "/bə.ɦən/", "noun", "f", ["sister"], "मेरी बहन डॉक्टर है।", "meri bahan doctor hai.", "My sister is a doctor.", "behen"),
    _entry("आदमी", "aadmi", "/ɑːd̪.miː/", "noun", "m", ["man", "person"], "वह आदमी बहुत दयालु है।", "vah aadmi bahut dayalu hai.", "That man is very kind.", "admi"),
    _entry("औरत", "aurat", "/ɔː.ɾət̪/", "noun", "f", ["woman"], "वह औरत मेरी पड़ोसी हैं।", "vah aurat meri padosi hain.", "That woman is my neighbor."),
    _entry("लड़का", "ladka", "/ləɽ.kɑː/", "noun", "m", ["boy"], "लड़का पार्क में खेल रहा है।", "ladka park mein khel raha hai.", "The boy is playing in the park.", "larka"),
    _entry("लड़की", "ladki", "/ləɽ.kiː/", "noun", "f", ["girl"], "लड़की गाना गा रही है।", "ladki gaana ga rahi hai.", "The girl is singing a song.", "larki"),
    _entry("बच्चा", "bachcha", "/bətʃ.tʃɑː/", "noun", "m", ["child", "kid"], "बच्चा मुस्कुरा रहा है।", "bachcha muskura raha hai.", "The child is smiling."),
    _entry("समय", "samay", "/sə.məj/", "noun", "m", ["time"], "अभी क्या समय हुआ है?", "abhi kya samay hua hai?", "What time is it right now?"),
    _entry("दिन", "din", "/d̪ɪn/", "noun", "m", ["day"], "आज बहुत अच्छा दिन है।", "aaj bahut achha din hai.", "Today is a very nice day."),
    _entry("रात", "raat", "/ɾɑːt̪/", "noun", "f", ["night"], "रात को तारे चमकते हैं।", "raat ko taare chamakte hain.", "Stars shine at night.", "rat"),
    _entry("सुबह", "subah", "/sʊ.bəɦ/", "noun", "f", ["morning"], "मैं सुबह जल्दी उठता हूँ।", "main subah jaldi uthta hoon.", "I wake up early in the morning."),
    _entry("शाम", "shaam", "/ʃɑːm/", "noun", "f", ["evening"], "हम शाम को मिलेंगे।", "hum shaam ko milenge.", "We will meet in the evening.", "sham"),
    _entry("आज", "aaj", "/ɑːdʒ/", "adverb", "n/a", ["today"], "आज मौसम सुहावना है।", "aaj mausam suhavna hai.", "The weather is pleasant today.", "aj"),
    _entry("कल", "kal", "/kəl/", "adverb", "n/a", ["tomorrow", "yesterday"], "हम कल फिर मिलेंगे।", "hum kal phir milenge.", "We will meet again tomorrow."),
    _entry("साल", "saal", "/sɑːl/", "noun", "m", ["year"], "नया साल मुबारक हो!", "naya saal mubaarak ho!", "Happy New Year!", "sal"),
    _entry("पैसा", "paisa", "/pɛː.sɑː/", "noun", "m", ["money", "paisa (1/100 rupee)"], "मेरे पास पर्याप्त पैसा है।", "mere paas paryaapt paisa hai.", "I have enough money."),
    _entry("रुपया", "rupaya", "/ɾʊ.pə.jɑː/", "noun", "m", ["rupee", "money"], "यह सौ रुपये का है।", "yah sau rupaye ka hai.", "This costs one hundred rupees."),
    _entry("बाज़ार", "bazaar", "/bɑː.zɑːɾ/", "noun", "m", ["market", "bazaar"], "बाज़ार यहाँ से पास है।", "bazaar yahan se paas hai.", "The market is close to here.", "bazar"),
    _entry("दुकान", "dukaan", "/d̪ʊ.kɑːn/", "noun", "f", ["shop", "store"], "वह किताबों की दुकान है।", "vah kitaabon ki dukaan hai.", "That is a bookstore.", "dukan"),
    _entry("सड़क", "sadak", "/sə.ɽək/", "noun", "f", ["road", "street"], "यह सड़क सीधी जाती है।", "yah sadak seedhi jaati hai.", "This road goes straight.", "sarak"),
    _entry("गाड़ी", "gaadi", "/ɡɑː.ɽiː/", "noun", "f", ["car", "vehicle", "train"], "गाड़ी समय पर आ गई।", "gaadi samay par aa gayi.", "The train arrived on time.", "gadi"),
    _entry("शहर", "shahar", "/ʃə.ɦəɾ/", "noun", "m", ["city", "town"], "जयपुर एक सुंदर शहर है।", "jaipur ek sundar shahar hai.", "Jaipur is a beautiful city.", "shehar"),
    _entry("गाँव", "gaanv", "/ɡɑ̃ːʋ/", "noun", "m", ["village"], "मेरे दादाजी गाँव में रहते हैं।", "mere daadaji gaanv mein rahte hain.", "My grandfather lives in a village.", "gaon"),
    _entry("देश", "desh", "/d̪eːʃ/", "noun", "m", ["country", "nation"], "यह एक विशाल देश है।", "yah ek vishaal desh hai.", "This is a vast country."),
    _entry("भारत", "bharat", "/bʱɑː.ɾət̪/", "noun", "m", ["India"], "भारत की संस्कृति समृद्ध है।", "bharat ki sanskriti samriddh hai.", "India's culture is rich.", "bhaarat"),
    _entry("भाषा", "bhasha", "/bʱɑː.ʂɑː/", "noun", "f", ["language"], "हिंदी एक मधुर भाषा है।", "hindi ek madhur bhasha hai.", "Hindi is a sweet language."),
    _entry("हिंदी", "hindi", "/ɦɪn.d̪iː/", "noun", "f", ["Hindi language"], "मैं हिंदी सीख रहा हूँ।", "main hindi seekh raha hoon.", "I am learning Hindi."),
    _entry("अंग्रेज़ी", "angrezi", "/əŋ.ɡɾeː.ziː/", "noun", "f", ["English language"], "क्या आप अंग्रेज़ी बोलते हैं?", "kya aap angrezi bolte hain?", "Do you speak English?"),
    _entry("काम", "kaam", "/kɑːm/", "noun", "m", ["work", "job", "task"], "आज बहुत काम है।", "aaj bahut kaam hai.", "There is a lot of work today.", "kam"),
    _entry("मदद", "madad", "/mə.d̪əd̪/", "noun", "f", ["help", "assistance"], "क्या आप मेरी मदद कर सकते हैं?", "kya aap meri madad kar sakte hain?", "Can you help me?"),
    _entry("अस्पताल", "aspataal", "/əs.pə.t̪ɑːl/", "noun", "m", ["hospital"], "सबसे नज़दीकी अस्पताल कहाँ है?", "sabse nazdeeki aspataal kahan hai?", "Where is the nearest hospital?", "aspatal"),
    _entry("दवाई", "dawaai", "/d̪ə.ʋɑː.iː/", "noun", "f", ["medicine"], "समय पर दवाई लीजिए।", "samay par dawaai lijiye.", "Please take your medicine on time.", "dawai"),
    _entry("दिल", "dil", "/d̪ɪl/", "noun", "m", ["heart"], "मेरा दिल खुश है।", "mera dil khush hai.", "My heart is happy."),
    _entry("आँख", "aankh", "/ɑ̃ːkʰ/", "noun", "f", ["eye"], "अपनी आँखों का ख्याल रखें।", "apni aankhon ka khyaal rakhein.", "Take care of your eyes.", "ankh"),
    _entry("हाथ", "haath", "/ɦɑːt̪ʰ/", "noun", "m", ["hand", "arm"], "खाने से पहले हाथ धोइए।", "khaane se pahle haath dhoiye.", "Wash your hands before eating.", "hath"),
    _entry("बारिश", "baarish", "/bɑː.ɾɪʃ/", "noun", "f", ["rain"], "बाहर बारिश हो रही है।", "baahar baarish ho rahi hai.", "It is raining outside.", "barish"),

    # --- Adjectives (22) ---
    _entry("अच्छा", "achha", "/ətʃ.tʃʰɑː/", "adjective", "m", ["good", "nice", "okay"], "यह बहुत अच्छा विचार है।", "yah bahut achha vichaar hai.", "This is a very good idea.", "accha"),
    _entry("बुरा", "bura", "/bʊ.ɾɑː/", "adjective", "m", ["bad"], "बुरा मत मानिए।", "bura mat maaniye.", "Please don't feel bad."),
    _entry("बड़ा", "bada", "/bə.ɽɑː/", "adjective", "m", ["big", "large", "elder"], "यह घर बहुत बड़ा है।", "yah ghar bahut bada hai.", "This house is very big.", "bara"),
    _entry("छोटा", "chhota", "/tʃʰoː.ʈɑː/", "adjective", "m", ["small", "little", "younger"], "यह एक छोटा शहर है।", "yah ek chhota shahar hai.", "This is a small city.", "chota"),
    _entry("नया", "naya", "/nə.jɑː/", "adjective", "m", ["new"], "मेरा फोन नया है।", "mera phone naya hai.", "My phone is new."),
    _entry("पुराना", "puraana", "/pʊ.ɾɑː.nɑː/", "adjective", "m", ["old (things)", "ancient"], "यह मंदिर बहुत पुराना है।", "yah mandir bahut puraana hai.", "This temple is very old.", "purana"),
    _entry("गर्म", "garm", "/ɡəɾm/", "adjective", "n/a", ["hot", "warm"], "चाय बहुत गर्म है।", "chai bahut garm hai.", "The tea is very hot.", "garam"),
    _entry("ठंडा", "thanda", "/ʈʰəɳ.ɖɑː/", "adjective", "m", ["cold", "cool"], "आज हवा ठंडी है।", "aaj hawa thandi hai.", "The breeze is cool today."),
    _entry("मीठा", "meetha", "/miː.ʈʰɑː/", "adjective", "m", ["sweet"], "यह आम बहुत मीठा है।", "yah aam bahut meetha hai.", "This mango is very sweet.", "mitha"),
    _entry("तीखा", "teekha", "/t̪iː.kʰɑː/", "adjective", "m", ["spicy", "sharp"], "कृपया खाना ज़्यादा तीखा मत बनाइए।", "kripya khaana zyaada teekha mat banaaiye.", "Please don't make the food too spicy.", "tikha"),
    _entry("साफ़", "saaf", "/sɑːf/", "adjective", "n/a", ["clean", "clear"], "यह पानी साफ़ है।", "yah paani saaf hai.", "This water is clean.", "saf"),
    _entry("आसान", "aasaan", "/ɑː.sɑːn/", "adjective", "n/a", ["easy", "simple"], "यह सवाल आसान है।", "yah sawaal aasaan hai.", "This question is easy.", "asan"),
    _entry("मुश्किल", "mushkil", "/mʊʃ.kɪl/", "adjective", "n/a", ["difficult", "hard"], "यह काम मुश्किल नहीं है।", "yah kaam mushkil nahin hai.", "This task is not difficult."),
    _entry("खुश", "khush", "/kʰʊʃ/", "adjective", "n/a", ["happy", "glad"], "मैं आज बहुत खुश हूँ।", "main aaj bahut khush hoon.", "I am very happy today."),
    _entry("ठीक", "theek", "/ʈʰiːk/", "adjective", "n/a", ["fine", "okay", "correct", "right"], "मैं बिल्कुल ठीक हूँ।", "main bilkul theek hoon.", "I am completely fine.", "thik"),
    _entry("सुंदर", "sundar", "/sʊn.d̪əɾ/", "adjective", "n/a", ["beautiful", "pretty"], "यह फूल बहुत सुंदर है।", "yah phool bahut sundar hai.", "This flower is very beautiful."),
    _entry("महँगा", "mahanga", "/mə.ɦəŋ.ɡɑː/", "adjective", "m", ["expensive"], "यह होटल महँगा है।", "yah hotel mahanga hai.", "This hotel is expensive.", "mehenga"),
    _entry("सस्ता", "sasta", "/səs.t̪ɑː/", "adjective", "m", ["cheap", "inexpensive"], "यहाँ फल सस्ते हैं।", "yahan phal saste hain.", "Fruits are cheap here."),
    _entry("बहुत", "bahut", "/bə.ɦʊt̪/", "adverb", "n/a", ["very", "much", "many", "a lot"], "बहुत धन्यवाद!", "bahut dhanyavaad!", "Thank you very much!", "bohot"),
    _entry("थोड़ा", "thoda", "/t̪ʰoː.ɽɑː/", "adjective", "m", ["a little", "some", "few"], "मैं थोड़ी हिंदी बोलता हूँ।", "main thodi hindi bolta hoon.", "I speak a little Hindi."),
    _entry("सब", "sab", "/səb/", "pronoun", "n/a", ["all", "everyone", "everything"], "सब लोग आ गए हैं।", "sab log aa gaye hain.", "Everyone has arrived."),
    _entry("धीरे", "dheere", "/d̪ʱiː.ɾeː/", "adverb", "n/a", ["slowly", "softly"], "कृपया धीरे बोलिए।", "kripya dheere boliye.", "Please speak slowly.", "dhire"),

    # --- Postpositions, Conjunctions & Particles (14) ---
    _entry("में", "mein", "/mẽː/", "postposition", "n/a", ["in", "inside", "at"], "किताब बैग में है।", "kitaab bag mein hai.", "The book is in the bag.", "me"),
    _entry("पर", "par", "/pəɾ/", "postposition", "n/a", ["on", "at", "but"], "कप मेज़ पर है।", "cup mez par hai.", "The cup is on the table."),
    _entry("को", "ko", "/koː/", "postposition", "n/a", ["to", "for", "object marker"], "राम को किताब दो।", "raam ko kitaab do.", "Give the book to Ram."),
    _entry("से", "se", "/seː/", "postposition", "n/a", ["from", "with", "by", "than"], "मैं अमेरिका से हूँ।", "main amerika se hoon.", "I am from America."),
    _entry("का", "ka", "/kɑː/", "postposition", "m", ["of", "'s (masculine singular)"], "भारत का झंडा।", "bharat ka jhanda.", "The flag of India."),
    _entry("की", "ki", "/kiː/", "postposition", "f", ["of", "'s (feminine)"], "हिंदी की किताब।", "hindi ki kitaab.", "A book of Hindi."),
    _entry("के", "ke", "/keː/", "postposition", "m", ["of", "'s (masculine plural / oblique)"], "मेरे दोस्त के घर।", "mere dost ke ghar.", "At my friend's house."),
    _entry("ने", "ne", "/neː/", "postposition", "n/a", ["ergative subject marker (past transitive)"], "मैंने खाना खाया।", "maine khaana khaaya.", "I ate food."),
    _entry("और", "aur", "/ɔːɾ/", "conjunction", "n/a", ["and", "more"], "चाय और बिस्कुट।", "chai aur biscuit.", "Tea and biscuits."),
    _entry("या", "ya", "/jɑː/", "conjunction", "n/a", ["or"], "चाय या कॉफ़ी?", "chai ya coffee?", "Tea or coffee?"),
    _entry("लेकिन", "lekin", "/leː.kɪn/", "conjunction", "n/a", ["but", "however"], "मैं थका हूँ, लेकिन खुश हूँ।", "main thaka hoon, lekin khush hoon.", "I am tired, but happy."),
    _entry("क्योंकि", "kyonki", "/kjõː.kɪ/", "conjunction", "n/a", ["because"], "मैं नहीं आया क्योंकि बारिश थी।", "main nahin aaya kyonki baarish thi.", "I didn't come because it was raining.", "kyunki"),
    _entry("हाँ", "haan", "/ɦɑ̃ː/", "particle", "n/a", ["yes"], "हाँ, मैं तैयार हूँ।", "haan, main taiyaar hoon.", "Yes, I am ready.", "han"),
    _entry("नहीं", "nahin", "/nə.ɦĩː/", "particle", "n/a", ["no", "not"], "नहीं, धन्यवाद।", "nahin, dhanyavaad.", "No, thank you.", "nahi"),

    # --- Numbers (14) ---
    _entry("शून्य", "shoonya", "/ʃuːn.jə/", "number", "m", ["zero", "0"], "तापमान शून्य है।", "taapmaan shoonya hai.", "The temperature is zero.", "shunya"),
    _entry("एक", "ek", "/eːk/", "number", "n/a", ["one", "1", "a", "an"], "मुझे एक टिकट चाहिए।", "mujhe ek ticket chahiye.", "I need one ticket."),
    _entry("दो", "do", "/d̪oː/", "number", "n/a", ["two", "2"], "दो कप चाय लाइए।", "do cup chai laaiye.", "Please bring two cups of tea."),
    _entry("तीन", "teen", "/t̪iːn/", "number", "n/a", ["three", "3"], "मेरे तीन दोस्त हैं।", "mere teen dost hain.", "I have three friends.", "tin"),
    _entry("चार", "chaar", "/tʃɑːɾ/", "number", "n/a", ["four", "4"], "कमरे में चार कुर्सियाँ हैं।", "kamre mein chaar kursiyaan hain.", "There are four chairs in the room.", "char"),
    _entry("पाँच", "paanch", "/pɑ̃ːtʃ/", "number", "n/a", ["five", "5"], "पाँच मिनट रुकिए।", "paanch minat rukiye.", "Please wait five minutes.", "panch"),
    _entry("छह", "chhah", "/tʃʰəɦ/", "number", "n/a", ["six", "6"], "मैं छह बजे उठता हूँ।", "main chhah baje uthta hoon.", "I wake up at six o'clock.", "cheh"),
    _entry("सात", "saat", "/sɑːt̪/", "number", "n/a", ["seven", "7"], "सप्ताह में सात दिन होते हैं।", "saptaah mein saat din hote hain.", "There are seven days in a week.", "sat"),
    _entry("आठ", "aath", "/ɑːʈʰ/", "number", "n/a", ["eight", "8"], "स्कूल आठ बजे शुरू होता है।", "school aath baje shuru hota hai.", "School starts at eight o'clock.", "ath"),
    _entry("नौ", "nau", "/nɔː/", "number", "n/a", ["nine", "9"], "नौ बजे मिलते हैं।", "nau baje milte hain.", "Let's meet at nine o'clock."),
    _entry("दस", "das", "/d̪əs/", "number", "n/a", ["ten", "10"], "यह दस रुपये का है।", "yah das rupaye ka hai.", "This is ten rupees."),
    _entry("बीस", "bees", "/biːs/", "number", "n/a", ["twenty", "20"], "मेरे पास बीस रुपये हैं।", "mere paas bees rupaye hain.", "I have twenty rupees.", "bis"),
    _entry("सौ", "sau", "/sɔː/", "number", "n/a", ["hundred", "100"], "एक सौ प्रतिशत।", "ek sau pratishat.", "One hundred percent."),
    _entry("हज़ार", "hazaar", "/ɦə.zɑːɾ/", "number", "m", ["thousand", "1000"], "एक हज़ार रुपये।", "ek hazaar rupaye.", "One thousand rupees.", "hazar"),

    # --- Greetings & Survival Phrases (12) ---
    _entry("नमस्ते", "namaste", "/nə.məs.t̪eː/", "phrase", "n/a", ["hello", "greetings", "goodbye (respectful)"], "नमस्ते, आप कैसे हैं?", "namaste, aap kaise hain?", "Hello, how are you?"),
    _entry("धन्यवाद", "dhanyavaad", "/d̪ʱən.jə.ʋɑːd̪/", "phrase", "m", ["thank you", "thanks"], "आपकी मदद के लिए धन्यवाद।", "aapki madad ke liye dhanyavaad.", "Thank you for your help.", "dhanyawad"),
    _entry("शुक्रिया", "shukriya", "/ʃʊk.ɾɪ.jɑː/", "phrase", "m", ["thank you", "thanks"], "बहुत-बहुत शुक्रिया!", "bahut-bahut shukriya!", "Thank you very much!"),
    _entry("कृपया", "kripya", "/kɾɪ.pə.jɑː/", "adverb", "n/a", ["please", "kindly"], "कृपया यहाँ बैठिए।", "kripya yahan baithiye.", "Please sit here.", "kripaya"),
    _entry("माफ़ कीजिए", "maaf kijiye", "/mɑːf kiː.dʒɪ.jeː/", "phrase", "n/a", ["excuse me", "sorry", "pardon me"], "माफ़ कीजिए, मैं देर से आया।", "maaf kijiye, main der se aaya.", "Sorry, I arrived late.", "maf kijiye"),
    _entry("आप कैसे हैं?", "aap kaise hain?", "/ɑːp kɛː.seː ɦɛ̃ː/", "phrase", "n/a", ["How are you? (formal)"], "नमस्ते जी, आप कैसे हैं?", "namaste ji, aap kaise hain?", "Hello, how are you?"),
    _entry("मैं ठीक हूँ", "main theek hoon", "/mɛ̃ː ʈʰiːk ɦũː/", "phrase", "n/a", ["I am fine", "I am good"], "मैं ठीक हूँ, धन्यवाद।", "main theek hoon, dhanyavaad.", "I am fine, thank you.", "main thik hun"),
    _entry("आपका नाम क्या है?", "aapka naam kya hai?", "/ɑːp.kɑː nɑːm kjɑː ɦɛː/", "phrase", "n/a", ["What is your name? (formal)"], "नमस्ते, आपका नाम क्या है?", "namaste, aapka naam kya hai?", "Hello, what is your name?"),
    _entry("मैं नहीं समझा", "main nahin samjha", "/mɛ̃ː nə.ɦĩː səm.dʒʱɑː/", "phrase", "n/a", ["I don't understand (masculine speaker)"], "माफ़ कीजिए, मैं नहीं समझा।", "maaf kijiye, main nahin samjha.", "Sorry, I didn't understand.", "main nahi samjha"),
    _entry("फिर मिलेंगे", "phir milenge", "/pʰɪɾ mɪ.leːŋ.ɡeː/", "phrase", "n/a", ["see you again", "goodbye"], "अच्छा, फिर मिलेंगे!", "achha, phir milenge!", "Okay, see you again!"),
    _entry("शुभ प्रभात", "shubh prabhaat", "/ʃʊbʱ pɾə.bʱɑːt̪/", "phrase", "n/a", ["good morning"], "शुभ प्रभात, आपका दिन शुभ हो।", "shubh prabhaat, aapka din shubh ho.", "Good morning, have a great day.", "shubh prabhat"),
    _entry("शुभ रात्रि", "shubh raatri", "/ʃʊbʱ ɾɑːt̪.ɾɪ/", "phrase", "n/a", ["good night"], "शुभ रात्रि, अच्छे सपने देखें।", "shubh raatri, achhe sapne dekhein.", "Good night, sweet dreams.", "shubh ratri"),
]
