from typing import Dict, Any, List

class SchemeNavigatorTool:
    """
    Evaluates street vendor eligibility, prepares document checklists,
    and guides vendors through PM SVANidhi micro-credit and municipal vending schemes.
    """
    
    @staticmethod
    def evaluate_eligibility(
        has_aadhaar: bool = True,
        has_bank_account: bool = True,
        has_tvc_card: bool = False,
        vending_since_years: float = 2.0,
        has_repaid_earlier_loans: bool = True
    ) -> Dict[str, Any]:
        """
        Calculates qualifying PM SVANidhi loan tranche and potential interest subsidies.
        """
        eligible = has_aadhaar and has_bank_account
        
        reasons = []
        if not has_aadhaar:
            reasons.append("Aadhaar card linked with active mobile is mandatory for e-KYC.")
        if not has_bank_account:
            reasons.append("Active bank account (IFSC & Account No) required for direct DBT disbursement.")

        max_recommended_tranche = 1
        max_amount = 10000
        
        if eligible:
            if has_repaid_earlier_loans and vending_since_years >= 2.0 and has_tvc_card:
                max_recommended_tranche = 3
                max_amount = 50000
            elif has_repaid_earlier_loans and vending_since_years >= 1.0:
                max_recommended_tranche = 2
                max_amount = 20000
            else:
                max_recommended_tranche = 1
                max_amount = 10000

        checklist = [
            {"item": "Aadhaar Card with linked mobile OTP", "status": "Ready" if has_aadhaar else "Action Needed"},
            {"item": "Bank Account Passbook / IFSC code", "status": "Ready" if has_bank_account else "Action Needed"},
            {"item": "Certificate of Vending (CoV) / TVC Survey Card", "status": "Available" if has_tvc_card else "Get LoR from Municipal Ward"},
            {"item": "UPI VPA / QR Code for Digital Cashback", "status": "Recommended"}
        ]

        return {
            "eligible": eligible,
            "recommended_tranche": f"Tranche {max_recommended_tranche}",
            "eligible_loan_amount": f"₹{max_amount:,}",
            "interest_subsidy": "7% per annum quarterly credit",
            "annual_cashback_potential": "₹1,200 (₹100/month on UPI transactions)",
            "action_checklist": checklist,
            "disqualification_reasons": reasons,
            "portal_url": "https://pmsvanidhi.mohua.gov.in"
        }

scheme_tool = SchemeNavigatorTool()
