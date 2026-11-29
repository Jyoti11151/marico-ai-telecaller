"""Telephony adapter (Twilio-style webhooks, TwiML). A voice platform (Twilio / Exotel / Plivo / Knowlarity) does telephony + speech
recognition (<Gather input="speech">) + TTS (<Say>), and POSTs each recognised utterance here; the reply is the same CallSession brain used in the web demo.
Written and unit-tested against simulated webhooks; NOT run against a live carrier in this submission."""
from xml.sax.saxutils import escape

def twiml_gather(text, lang, action):
    return (f'<?xml version="1.0" encoding="UTF-8"?><Response><Gather input="speech" language="{lang}" speechTimeout="auto" action="{escape(action)}" method="POST">'
            f'<Say language="{lang}">{escape(text)}</Say></Gather><Redirect method="POST">{escape(action)}</Redirect></Response>')

def twiml_say_hangup(text, lang):
    return f'<?xml version="1.0" encoding="UTF-8"?><Response><Say language="{lang}">{escape(text)}</Say><Hangup/></Response>'

def twiml_hangup(): return '<?xml version="1.0" encoding="UTF-8"?><Response><Hangup/></Response>'
