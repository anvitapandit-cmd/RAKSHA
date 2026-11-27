"""Demo data: a realistic Pune flood-day mix in Marathi, Hindi and English.

(minutes_ago, language, text). Includes vague reports with no location so the follow-up flow
can be shown, and a cluster of reports around Karve Road / Nal Stop.
"""

SEED = [
    (95, "mr", "कर्वे रोडवर खूप पाणी शिरले आहे, तळमजल्यावरील घरांमध्ये पाणी घुसले आहे. आम्हाला तातडीने मदत हवी आहे."),
    (88, "mr", "कोथरूडमध्ये नदीकाठी पूर आला आहे, ६ जण अडकले आहेत, लहान मुले पण आहेत. वाचवा!"),
    (80, "hi", "सिंहगड रोड पर बहुत पानी भर गया है, गाड़ियाँ डूब गई हैं, लोग फंसे हुए हैं, कृपया मदद भेजिए।"),
    (74, "en", "Severe flooding near Karve Road, water entering ground floor houses. About 10 people including elderly need help."),
    (66, "en", "Fire in a godown at Hadapsar, thick smoke, 3 people stuck on the first floor. Please send fire brigade urgently."),
    (60, "hi", "कात्रज में एक पुरानी इमारत की दीवार गिर गई है, दो लोग मलबे में दबे हैं, एम्बुलेंस चाहिए।"),
    (55, "mr", "बाणेरमध्ये मोठे झाड रस्त्यावर पडले आहे, रस्ता बंद आहे."),
    (49, "en", "Live electric wire fell near Bhide Bridge in the water, someone got a shock, needs ambulance."),
    (44, "hi", "हमारे इलाके में पानी भर रहा है, मदद चाहिए।"),
    (40, "mr", "हडपसरमध्ये सोसायटीच्या मागे पाणी साचले आहे, थोडे पाणी आहे, काही अडचण नाही."),
    (34, "en", "Medical emergency at Kharadi, elderly man unconscious, family needs an ambulance."),
    (28, "mr", "सहकारनगर आंबिल ओढ्याला पूर आला आहे, पाणी घरात शिरले, ४ कुटुंबे अडकली आहेत, बोट हवी."),
    (22, "en", "Mudslide on the road near Dhayari, vehicles cannot pass."),
    (17, "hi", "वाकड में कचरे के ढेर में आग लग गई है, धुआं फैल रहा है।"),
    (11, "en", "Help! Something is wrong, please come quickly"),
    (6, "en", "Water logging at Swargate bus stand, roads blocked, traffic jam, some people stranded."),
    (3, "mr", "कर्वे रोड, नळस्टॉपजवळ पाणी वाढत आहे, ७ जण पहिल्या मजल्यावर अडकले आहेत."),
]
