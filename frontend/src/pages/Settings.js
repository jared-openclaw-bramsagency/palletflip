import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/card';
import { Separator } from '../components/ui/separator';
import { Badge } from '../components/ui/badge';
import { ArrowLeft, LogOut, Package, Check, ExternalLink, CreditCard, Loader2 } from 'lucide-react';
import { useAuth } from '../App';

// REMINDER: DO NOT HARDCODE THE URL - use same origin to avoid cross-domain cookie issues
const API = `${window.location.origin}/api`;

export default function Settings({ user }) {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { refreshUser } = useAuth();
  const [ebayStatus, setEbayStatus] = useState({ connected: false });
  const [connecting, setConnecting] = useState(false);
  const [subscribing, setSubscribing] = useState(false);
  const [paymentStatus, setPaymentStatus] = useState(null);

  useEffect(() => {
    const checkEbayStatus = async () => {
      try {
        const response = await axios.get(`${API}/ebay/status`, {
          withCredentials: true
        });
        setEbayStatus(response.data);
      } catch (error) {
        console.error('Failed to check eBay status:', error);
      }
    };
    checkEbayStatus();
  }, []);

  // Poll payment status if returning from Stripe
  useEffect(() => {
    const sessionId = searchParams.get('session_id');
    if (!sessionId) return;

    let attempts = 0;
    const maxAttempts = 5;

    const pollStatus = async () => {
      try {
        const response = await axios.get(`${API}/stripe/status/${sessionId}`, {
          withCredentials: true
        });
        if (response.data.payment_status === 'paid') {
          setPaymentStatus('success');
          refreshUser();
          // Clean URL
          window.history.replaceState(null, '', '/settings');
          return;
        }
        if (response.data.status === 'expired') {
          setPaymentStatus('expired');
          return;
        }
        attempts++;
        if (attempts < maxAttempts) {
          setTimeout(pollStatus, 2000);
        } else {
          setPaymentStatus('pending');
        }
      } catch (error) {
        console.error('Failed to check payment status:', error);
        setPaymentStatus('error');
      }
    };

    setPaymentStatus('checking');
    pollStatus();
  }, [searchParams, refreshUser]);

  const handleConnectEbay = async () => {
    setConnecting(true);
    try {
      const response = await axios.get(`${API}/ebay/auth/start`, {
        withCredentials: true
      });
      window.location.href = response.data.auth_url;
    } catch (error) {
      console.error('Failed to start eBay auth:', error);
      alert('Failed to connect eBay account');
      setConnecting(false);
    }
  };

  const handleSubscribe = async () => {
    setSubscribing(true);
    try {
      const response = await axios.post(`${API}/stripe/create-subscription`, {
        origin_url: window.location.origin
      }, { withCredentials: true });
      // Redirect to Stripe Checkout
      window.location.href = response.data.url;
    } catch (error) {
      console.error('Failed to create subscription:', error);
      alert('Failed to start subscription. Please try again.');
      setSubscribing(false);
    }
  };

  const handleLogout = async () => {
    try {
      await axios.post(`${API}/auth/logout`, {}, {
        withCredentials: true
      });
      navigate('/');
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const isSubscribed = user?.subscription_status === 'active';

  return (
    <div className="min-h-screen bg-background" data-testid="settings-screen">
      {/* Top Bar */}
      <div className="sticky top-0 z-30 bg-white/80 backdrop-blur border-b border-slate-200/60">
        <div className="container max-w-5xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between">
          <Button variant="ghost" size="sm" onClick={() => navigate('/dashboard')}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Button>
          <h2 className="text-lg font-semibold">Settings</h2>
          <div className="w-20"></div>
        </div>
      </div>

      <div className="container max-w-2xl mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6">
        {/* Payment Status Banner */}
        {paymentStatus === 'checking' && (
          <Card className="rounded-2xl border-blue-200 bg-blue-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
                <p className="text-blue-800 font-medium">Verifying your payment...</p>
              </div>
            </CardContent>
          </Card>
        )}
        {paymentStatus === 'success' && (
          <Card className="rounded-2xl border-green-200 bg-green-50" data-testid="subscription-success">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <Check className="w-5 h-5 text-green-600" />
                <p className="text-green-800 font-medium">Subscription activated! You now have unlimited listings.</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Subscription Section */}
        <Card className="rounded-2xl border-slate-200/70" data-testid="subscription-card">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CreditCard className="w-5 h-5" />
              Subscription
            </CardTitle>
            <CardDescription>Manage your PalletFlip plan</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {isSubscribed ? (
              <div className="flex items-center gap-3 p-4 bg-green-50 rounded-xl border border-green-200">
                <div className="flex-shrink-0 w-10 h-10 rounded-full bg-green-100 flex items-center justify-center">
                  <Check className="w-5 h-5 text-green-600" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <p className="font-semibold text-green-900">PalletFlip Pro</p>
                    <Badge className="bg-green-600 text-white text-xs">Active</Badge>
                  </div>
                  <p className="text-sm text-green-700">$5/mo + $0.20 per listing analyzed</p>
                  <p className="text-xs text-green-600 mt-1">
                    {user?.listings_analyzed || 0} listings analyzed total
                  </p>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="p-4 bg-slate-50 rounded-xl border border-slate-200">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-sm font-medium text-slate-700">Free Plan</span>
                    <Badge variant="outline" className="text-xs">Current</Badge>
                  </div>
                  <div className="flex items-center gap-3 mb-3">
                    <div className="flex-1 h-2 bg-slate-200 rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all"
                        style={{
                          width: `${Math.min(((user?.listings_analyzed || 0) / 2) * 100, 100)}%`,
                          backgroundColor: (user?.listings_analyzed || 0) >= 2 ? '#dc2626' : '#0d9488'
                        }}
                      />
                    </div>
                    <span className="text-sm font-semibold text-slate-600 whitespace-nowrap">
                      {user?.listings_analyzed || 0} / 2
                    </span>
                  </div>
                  {(user?.listings_analyzed || 0) >= 2 && (
                    <p className="text-xs text-red-600">You've used all your free listings.</p>
                  )}
                </div>

                <Separator />

                <div className="p-4 bg-primary/5 rounded-xl border border-primary/20">
                  <p className="font-semibold text-slate-900 mb-1">PalletFlip Pro</p>
                  <p className="text-2xl font-bold text-slate-900 mb-1">
                    $5<span className="text-sm font-normal text-muted-foreground">/month</span>
                  </p>
                  <p className="text-sm text-muted-foreground mb-3">+ $0.20 per listing analyzed</p>
                  <ul className="text-sm text-slate-700 space-y-1 mb-4">
                    <li className="flex items-center gap-2"><Check className="w-3 h-3 text-primary" /> Unlimited listings</li>
                    <li className="flex items-center gap-2"><Check className="w-3 h-3 text-primary" /> AI background removal</li>
                    <li className="flex items-center gap-2"><Check className="w-3 h-3 text-primary" /> eBay price research</li>
                    <li className="flex items-center gap-2"><Check className="w-3 h-3 text-primary" /> One-click eBay posting</li>
                  </ul>
                  <Button
                    onClick={handleSubscribe}
                    disabled={subscribing}
                    className="w-full min-h-11"
                    data-testid="subscribe-button"
                  >
                    {subscribing ? (
                      <><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Redirecting to checkout...</>
                    ) : (
                      'Subscribe Now'
                    )}
                  </Button>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Account Section */}
        <Card className="rounded-2xl border-slate-200/70">
          <CardHeader>
            <CardTitle>Account</CardTitle>
            <CardDescription>Your Google account information</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4">
              <img
                src={user?.picture || `https://ui-avatars.com/api/?name=${user?.name}`}
                alt={user?.name}
                className="w-16 h-16 rounded-full"
              />
              <div className="flex-1">
                <p className="font-semibold">{user?.name}</p>
                <p className="text-sm text-muted-foreground">{user?.email}</p>
              </div>
            </div>
            <Separator />
            <Button
              variant="outline"
              onClick={handleLogout}
              className="w-full"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Sign Out
            </Button>
          </CardContent>
        </Card>

        {/* eBay Connection */}
        <Card className="rounded-2xl border-slate-200/70">
          <CardHeader>
            <CardTitle>eBay Connection</CardTitle>
            <CardDescription>Connect your eBay account to post listings</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {ebayStatus.connected ? (
              <div className="flex items-center gap-3 p-4 bg-green-50 rounded-xl border border-green-200">
                <div className="flex-shrink-0 w-10 h-10 rounded-full bg-green-100 flex items-center justify-center">
                  <Check className="w-5 h-5 text-green-600" />
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-green-900">Connected</p>
                  <p className="text-sm text-green-700">Your eBay account is linked</p>
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="flex items-start gap-3 p-4 bg-slate-50 rounded-xl border border-slate-200">
                  <Package className="w-5 h-5 text-slate-500 mt-0.5" />
                  <div className="flex-1">
                    <p className="text-sm text-slate-700">
                      Connect your eBay account to enable posting listings directly to eBay.
                    </p>
                  </div>
                </div>
                <Button
                  onClick={handleConnectEbay}
                  disabled={connecting}
                  className="w-full min-h-11"
                >
                  {connecting ? 'Connecting...' : 'Connect eBay Account'}
                  <ExternalLink className="w-4 h-4 ml-2" />
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
