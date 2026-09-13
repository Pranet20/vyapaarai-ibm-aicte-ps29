import io
import base64
from typing import Dict, Any, Optional
import qrcode
from qrcode.image.pil import PilImage

class MarketingTool:
    """
    Generates localized WhatsApp promotional flyers, festival broadcast copies,
    and dynamic UPI payment QR codes linked to PM SVANidhi cashback incentives.
    """
    
    @staticmethod
    def generate_upi_qr(
        upi_id: str = "vendor.ramesh@upi",
        vendor_name: str = "Ramesh Fruit Corner",
        amount: Optional[float] = None,
        note: str = "VyapaarAI Digital Vendor"
    ) -> Dict[str, Any]:
        """
        Creates standard NPCI UPI payload and generates high-res base64 QR Code.
        """
        clean_upi = upi_id.strip() if upi_id else "vendor.micro@upi"
        clean_name = vendor_name.strip() if vendor_name else "Street Vendor"
        
        # Build NPCI URI
        upi_uri = f"upi://pay?pa={clean_upi}&pn={clean_name}&cu=INR&tn={note}"
        if amount and amount > 0:
            upi_uri += f"&am={amount:.2f}"

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=3,
        )
        qr.add_data(upi_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="#1e3a8a", back_color="white")
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

        return {
            "upi_uri": upi_uri,
            "vpa": clean_upi,
            "vendor_name": clean_name,
            "amount": amount,
            "qr_base64": f"data:image/png;base64,{img_b64}",
            "cashback_eligible": True,
            "cashback_note": "Eligible for PM SVANidhi ₹100/month digital transaction cashback."
        }

    @staticmethod
    def generate_promotional_copy(
        vendor_name: str,
        commodity: str,
        location: str,
        discount_pct: int = 10,
        lang: str = "hi"
    ) -> Dict[str, str]:
        """
        Generates multilingual marketing copy tailored for WhatsApp status & customer groups.
        """
        vname = vendor_name or "हमारे ठेले"
        comm = commodity or "ताज़े फल व सब्ज़ियाँ"
        loc = location or "आपके नज़दीकी बाज़ार"

        templates = {
            "hi": {
                "headline": f"🛒 {vname} - ताज़े फल व सब्ज़ियों पर आज की ख़ास छूट!",
                "body": (
                    f"नमस्ते पड़ोसियों! 🙏\n"
                    f"आज सुबह मंडी से सीधे ताज़े और चुने हुए {comm} उपलब्ध हैं!\n"
                    f"📍 स्थान: {loc}\n"
                    f"💥 आज का विशेष ऑफ़र: UPI पेमेंट पर {discount_pct}% की तत्काल छूट!\n"
                    f"📲 सीधे ऑर्डर करने या होम डिलीवरी के लिए यहाँ रिप्लाई करें।"
                ),
                "hashtags": "#VocalForLocal #TaazaMandi #DigitalBharat #StreetVendor"
            },
            "mr": {
                "headline": f"🛒 {vname} - ताज्या मालावर आजची विशेष सूट!",
                "body": (
                    f"नमस्कार मित्रानो! 🙏\n"
                    f"आज सकाळी थेट मार्केट यार्ड मधून आलेले उत्तम प्रतीचे {comm} उपलब्ध आहेत!\n"
                    f"📍 ठिकाण: {loc}\n"
                    f"💥 आजची खास ऑफर: UPI पेमेंट वर {discount_pct}% झटपट सूट!\n"
                    f"📲 संपर्क किंवा ऑर्डरसाठी लगेच मेसेज करा."
                ),
                "hashtags": "#पुणेमार्केट #ताजीभाजी #डिजिटलभारत"
            },
            "ta": {
                "headline": f"🛒 {vname} - இன்றைய சிறப்பு தள்ளுபடி!",
                "body": (
                    f"வணக்கம்! 🙏\n"
                    f"இன்று கோயம்பேடு மொத்த சந்தையிலிருந்து நேரடியாக வந்த புதிய {comm} கிடைக்கும்!\n"
                    f"📍 இடம்: {loc}\n"
                    f"💥 சிறப்பு சலுகை: UPI மூலம் பணம் செலுத்தினால் {discount_pct}% தள்ளுபடி!\n"
                    f"📲 ஆர்டர் செய்ய உடனே தொடர்பு கொள்ளவும்."
                ),
                "hashtags": "#VocalForLocal #TamilNaduVendors #DigitalIndia"
            },
            "te": {
                "headline": f"🛒 {vname} - తాజా సరుకులపై ఈరోజు ప్రత్యేక ఆఫర్!",
                "body": (
                    f"నమస్కారం! 🙏\n"
                    f"ఈరోజు మార్కెట్ నుండి నేరుగా తెచ్చిన తాజా {comm} అందుబాటులో ఉన్నాయి!\n"
                    f"📍 ప్రాంతం: {loc}\n"
                    f"💥 ఆఫర్: UPI చెల్లింపులపై {discount_pct}% డిస్కౌంట్!\n"
                    f"📲 ఆర్డర్ కోసం ఇప్పుడే మెసేజ్ చేయండి."
                ),
                "hashtags": "#VocalForLocal #DigitalVyapaar"
            },
            "en": {
                "headline": f"🛒 {vname} - Fresh Morning Stock & Exclusive Discount!",
                "body": (
                    f"Hello Dear Customers! 👋\n"
                    f"Farm fresh, hand-sorted {comm} directly sourced from wholesale mandi is ready for you!\n"
                    f"📍 Location: {loc}\n"
                    f"💥 Today's Special: Get {discount_pct}% Instant Discount when you pay via UPI / QR code!\n"
                    f"📲 Message us now to reserve your basket or request quick pickup."
                ),
                "hashtags": "#VocalForLocal #SmartStreetVendor #ONDCReady #VyapaarAI"
            }
        }
        return templates.get(lang, templates["en"])

marketing_tool = MarketingTool()
