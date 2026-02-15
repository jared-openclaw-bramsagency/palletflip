import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Plus, Package, Home, Settings as SettingsIcon, LogOut } from 'lucide-react';

// REMINDER: DO NOT HARDCODE THE URL - use same origin to avoid cross-domain cookie issues
const API = `${window.location.origin}/api`;

export default function Dashboard({ user }) {
  const navigate = useNavigate();
  const [ebayStatus, setEbayStatus] = useState({ connected: false });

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

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* Top Bar */}
      <div className="sticky top-0 z-30 bg-white/80 backdrop-blur border-b border-slate-200/60" data-testid="app-topbar">
        <div className="container max-w-5xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between">
          <h2 className="text-lg font-semibold">PalletFlip</h2>
          <div className="flex items-center gap-2">
            {user && (
              <div className="flex items-center gap-2">
                <img
                  src={user.picture || `https://ui-avatars.com/api/?name=${user.name}`}
                  alt={user.name}
                  className="w-8 h-8 rounded-full"
                />
                <span className="hidden sm:inline text-sm">{user.name}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container max-w-5xl mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6">
        {/* eBay Connection Status */}
        {!ebayStatus.connected && (
          <Card className="rounded-2xl border-amber-200 bg-amber-50" data-testid="ebay-connect-card">
            <CardContent className="pt-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="w-12 h-12 rounded-full bg-amber-100 flex items-center justify-center">
                    <Package className="w-6 h-6 text-amber-600" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-amber-900 mb-1">Connect Your eBay Account</h3>
                  <p className="text-sm text-amber-700 mb-3">
                    To post listings to eBay, you need to connect your eBay account first.
                  </p>
                  <Button
                    onClick={() => navigate('/settings')}
                    className="bg-amber-600 hover:bg-amber-700"
                  >
                    Connect eBay Account
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Usage / Plan Status */}
        {user && user.subscription_status !== 'active' && (
          <Card className="rounded-2xl border-slate-200/70" data-testid="usage-status-card">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-slate-700">Free Listings Used</span>
                <Badge variant="outline" className="text-xs">Free Plan</Badge>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{
                      width: `${Math.min(((user.listings_analyzed || 0) / 2) * 100, 100)}%`,
                      backgroundColor: (user.listings_analyzed || 0) >= 2 ? '#dc2626' : '#0d9488'
                    }}
                  />
                </div>
                <span className="text-sm font-semibold text-slate-600 whitespace-nowrap">
                  {user.listings_analyzed || 0} / 2
                </span>
              </div>
              {(user.listings_analyzed || 0) >= 2 && (
                <Button
                  variant="link"
                  className="text-xs text-red-600 p-0 h-auto mt-2"
                  onClick={() => navigate('/settings')}
                >
                  Subscribe for $5/mo + $0.20/listing to continue →
                </Button>
              )}
            </CardContent>
          </Card>
        )}

        {/* Quick Action Card */}
        <Card
          className="rounded-2xl border-slate-200/70 soft-shadow cursor-pointer hover:lift-shadow transition-shadow"
          onClick={() => navigate('/create')}
          data-testid="dashboard-new-listing-card"
        >
          <CardContent className="p-6 sm:p-8">
            <div className="flex items-center gap-4">
              <div className="flex-shrink-0">
                <div className="w-16 h-16 rounded-xl bg-primary/10 flex items-center justify-center">
                  <Plus className="w-8 h-8 text-primary" />
                </div>
              </div>
              <div className="flex-1">
                <h3 className="text-xl font-semibold mb-1">Create New Listing</h3>
                <p className="text-muted-foreground">
                  Snap photos and let AI do the work
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Recent Listings */}
        <div>
          <h3 className="text-lg font-semibold mb-4">Recent Listings</h3>
          <Card className="rounded-2xl border-slate-200/70" data-testid="dashboard-recent-listings">
            <CardContent className="p-6">
              <div className="text-center py-8 text-muted-foreground">
                <Package className="w-12 h-12 mx-auto mb-3 opacity-40" />
                <p>No listings yet</p>
                <p className="text-sm mt-1">Create your first listing to get started</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Bottom Navigation */}
      <div
        className="fixed bottom-0 left-0 right-0 z-30 bg-white/90 backdrop-blur border-t border-slate-200/60"
        data-testid="bottom-nav"
      >
        <div className="container max-w-5xl mx-auto px-4 flex items-center justify-around py-3">
          <Button
            variant="ghost"
            className="flex flex-col items-center gap-1 h-auto py-2 text-primary"
            onClick={() => navigate('/dashboard')}
          >
            <Home className="w-5 h-5" />
            <span className="text-xs">Home</span>
          </Button>
          <Button
            variant="ghost"
            className="flex flex-col items-center gap-1 h-auto py-2"
            onClick={() => navigate('/create')}
          >
            <Plus className="w-5 h-5" />
            <span className="text-xs">New</span>
          </Button>
          <Button
            variant="ghost"
            className="flex flex-col items-center gap-1 h-auto py-2"
            onClick={() => navigate('/settings')}
          >
            <SettingsIcon className="w-5 h-5" />
            <span className="text-xs">Settings</span>
          </Button>
        </div>
      </div>
    </div>
  );
}
