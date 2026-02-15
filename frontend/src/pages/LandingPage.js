import React from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/card';
import { Package, Zap, DollarSign } from 'lucide-react';

export default function LandingPage() {
  const navigate = useNavigate();

  const handleGoogleSignIn = () => {
    // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    const redirectUrl = window.location.origin + '/dashboard';
    window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="hero-wash min-h-[35vh] sm:min-h-[40vh] flex items-center justify-center pt-12 sm:pt-16">
        <div className="container max-w-5xl mx-auto px-4 sm:px-6 text-center">
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-foreground mb-4">
            List Pallets on eBay in
            <span className="block text-primary">60 Seconds</span>
          </h1>
          <p className="text-base sm:text-xl text-muted-foreground max-w-md sm:max-w-2xl mx-auto mb-12 sm:mb-8 px-2">
            Snap photos. AI writes descriptions, finds pricing, and removes backgrounds. Post to eBay instantly.
          </p>
        </div>
      </div>

      <div className="container max-w-5xl mx-auto px-4 sm:px-6 -mt-8 sm:-mt-20">
        <Card className="soft-shadow rounded-2xl border-slate-200/70 max-w-md mx-auto" data-testid="login-card">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl">Get Started</CardTitle>
            <CardDescription>Sign in to start listing</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Button
              onClick={handleGoogleSignIn}
              className="w-full min-h-11 rounded-xl"
              size="lg"
              data-testid="google-auth-button"
            >
              <svg className="w-5 h-5 mr-2" viewBox="0 0 24 24">
                <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
              </svg>
              Continue with Google
            </Button>
            <p className="text-xs text-center text-muted-foreground leading-relaxed" data-testid="data-consent-disclaimer">
              By signing in, you agree to our{' '}
              <Link to="/terms" className="underline hover:text-foreground">Terms of Service</Link>
              {' '}and{' '}
              <Link to="/privacy" className="underline hover:text-foreground">Privacy Policy</Link>.
              We may use your contact information to send product updates and promotional offers. You can unsubscribe at any time.
            </p>
          </CardContent>
        </Card>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-16 mb-16">
          <Card className="rounded-2xl border-slate-200/70 text-center p-6">
            <Package className="w-12 h-12 mx-auto mb-4 text-primary" />
            <h3 className="text-lg font-semibold mb-2">Snap & Upload</h3>
            <p className="text-sm text-muted-foreground">
              Take 2-6 photos with your phone camera
            </p>
          </Card>
          <Card className="rounded-2xl border-slate-200/70 text-center p-6">
            <Zap className="w-12 h-12 mx-auto mb-4 text-primary" />
            <h3 className="text-lg font-semibold mb-2">AI Processing</h3>
            <p className="text-sm text-muted-foreground">
              Auto background removal + descriptions + pricing
            </p>
          </Card>
          <Card className="rounded-2xl border-slate-200/70 text-center p-6">
            <DollarSign className="w-12 h-12 mx-auto mb-4 text-primary" />
            <h3 className="text-lg font-semibold mb-2">Post to eBay</h3>
            <p className="text-sm text-muted-foreground">
              Review, edit, and publish in one click
            </p>
          </Card>
        </div>

        {/* Footer */}
        <div className="text-center pb-8 space-y-2">
          <div className="flex items-center justify-center gap-4 text-xs text-muted-foreground">
            <Link to="/privacy" className="hover:text-foreground underline">Privacy Policy</Link>
            <span>·</span>
            <Link to="/terms" className="hover:text-foreground underline">Terms of Service</Link>
          </div>
          <p className="text-xs text-muted-foreground">© 2026 Pallet Flipper Lister. All rights reserved.</p>
        </div>
      </div>
    </div>
  );
}
