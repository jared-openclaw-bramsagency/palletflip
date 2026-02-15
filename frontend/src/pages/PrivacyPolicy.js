import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { ArrowLeft } from 'lucide-react';

export default function PrivacyPolicy() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-background" data-testid="privacy-policy-page">
      <div className="sticky top-0 z-30 bg-white/80 backdrop-blur border-b border-slate-200/60">
        <div className="container max-w-3xl mx-auto px-4 sm:px-6 py-3 flex items-center">
          <Button variant="ghost" size="sm" onClick={() => navigate(-1)}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Button>
        </div>
      </div>

      <div className="container max-w-3xl mx-auto px-4 sm:px-6 py-8">
        <h1 className="text-3xl font-bold mb-2">Privacy Policy</h1>
        <p className="text-sm text-muted-foreground mb-8">Last updated: February 15, 2026</p>

        <div className="prose prose-slate max-w-none space-y-6 text-sm leading-relaxed text-slate-700">
          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">1. Information We Collect</h2>
            <p>When you use Pallet Flipper Lister ("the Service"), we collect the following information:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li><strong>Account Information:</strong> Name, email address, and profile picture provided through Google Sign-In.</li>
              <li><strong>Product Images:</strong> Photos you upload for listing analysis. These are processed temporarily and not stored permanently.</li>
              <li><strong>Listing Data:</strong> Product titles, descriptions, conditions, and pricing information generated during analysis. We retain text-based listing history.</li>
              <li><strong>Payment Information:</strong> Subscription and billing data processed through Stripe. We do not store your credit card numbers directly.</li>
              <li><strong>Usage Data:</strong> Number of listings analyzed, feature usage, and general app interaction data.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">2. How We Use Your Information</h2>
            <ul className="list-disc pl-5 space-y-1">
              <li>To provide and maintain the Service, including AI-powered listing analysis and eBay integration.</li>
              <li>To process payments and manage your subscription.</li>
              <li>To send you product updates, tips, and promotional offers related to our Service.</li>
              <li>To improve our Service and develop new features.</li>
              <li>To communicate with you about your account or transactions.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">3. Marketing Communications</h2>
            <p>By creating an account, you consent to receiving marketing communications from us, including product updates, tips, and promotional offers. You may unsubscribe from marketing emails at any time by clicking the "unsubscribe" link in any email or contacting us directly.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">4. Third-Party Services</h2>
            <p>We use the following third-party services to operate the Service:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li><strong>Google:</strong> For authentication (Sign-In). Subject to Google's Privacy Policy.</li>
              <li><strong>OpenAI:</strong> For AI-powered product analysis and image processing. Product images are sent to OpenAI for processing.</li>
              <li><strong>eBay:</strong> For pricing research and listing publication. Subject to eBay's API License Agreement and Privacy Policy.</li>
              <li><strong>Stripe:</strong> For payment processing. Subject to Stripe's Privacy Policy. We do not store your payment card details.</li>
              <li><strong>MongoDB Atlas:</strong> For secure data storage.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">5. Data Sharing</h2>
            <p>We may share your information in the following circumstances:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>With third-party service providers as described above to operate the Service.</li>
              <li>With your consent or at your direction (e.g., posting a listing to your eBay account).</li>
              <li>To comply with legal obligations or respond to lawful requests.</li>
              <li>We may use aggregated, anonymized data for business purposes including marketing and analytics.</li>
            </ul>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">6. Data Retention</h2>
            <p>We retain your account information and listing history for as long as your account is active. Product images are processed temporarily and deleted after analysis is complete. You may request deletion of your account and associated data by contacting us.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">7. Your Rights</h2>
            <p>Depending on your location, you may have the right to:</p>
            <ul className="list-disc pl-5 space-y-1 mt-2">
              <li>Access the personal data we hold about you.</li>
              <li>Request correction of inaccurate data.</li>
              <li>Request deletion of your data.</li>
              <li>Opt out of marketing communications.</li>
              <li>Request a copy of your data in a portable format.</li>
            </ul>
            <p className="mt-2">To exercise any of these rights, contact us at the email below.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">8. Children's Privacy</h2>
            <p>The Service is not intended for children under 13 years of age. We do not knowingly collect personal information from children under 13. If you believe we have collected data from a child under 13, please contact us immediately.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">9. Security</h2>
            <p>We implement reasonable security measures to protect your personal information, including encrypted connections (HTTPS), secure authentication, and secure payment processing through Stripe. However, no method of transmission over the Internet is 100% secure.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">10. Changes to This Policy</h2>
            <p>We may update this Privacy Policy from time to time. We will notify you of material changes by posting the updated policy on this page with a revised "Last updated" date.</p>
          </section>

          <section>
            <h2 className="text-lg font-semibold text-slate-900 mb-2">11. Contact Us</h2>
            <p>If you have questions about this Privacy Policy or your data, contact us at:</p>
            <p className="mt-1"><strong>Email:</strong> support@palletflipapp.com</p>
          </section>
        </div>
      </div>
    </div>
  );
}
