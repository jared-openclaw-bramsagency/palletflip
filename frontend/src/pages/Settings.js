import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/card';
import { Separator } from '../components/ui/separator';
import { ArrowLeft, LogOut, Package, Check, ExternalLink } from 'lucide-react';

// REMINDER: DO NOT HARDCODE THE URL - use same origin to avoid cross-domain cookie issues
const API = `${window.location.origin}/api`;

export default function Settings({ user }) {
  const navigate = useNavigate();
  const [ebayStatus, setEbayStatus] = useState({ connected: false });
  const [connecting, setConnecting] = useState(false);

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
                      You'll be redirected to eBay to authorize access.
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

        {/* About */}
        <Card className="rounded-2xl border-slate-200/70">
          <CardHeader>
            <CardTitle>About</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2 text-sm text-muted-foreground">
              <p><strong>PalletFlip</strong> - List pallets on eBay in 60 seconds</p>
              <p>Version 1.0.0</p>
              <p className="text-xs mt-4">
                © 2026 PalletFlip. All rights reserved.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
