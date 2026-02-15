import React, { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../App';

// REMINDER: DO NOT HARDCODE THE URL - use same origin to avoid cross-domain cookie issues
const API = `${window.location.origin}/api`;

export default function AuthCallback() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const hasProcessed = useRef(false);

  useEffect(() => {
    // useRef prevents double-processing under StrictMode
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const processSession = async () => {
      try {
        const hash = window.location.hash;
        console.log('AuthCallback: Processing hash:', hash);

        if (!hash.includes('session_id=')) {
          console.log('AuthCallback: No session_id found, redirecting to dashboard');
          navigate('/dashboard', { replace: true });
          return;
        }

        const sessionId = hash.split('session_id=')[1].split('&')[0];
        console.log('AuthCallback: Extracted session_id:', sessionId.substring(0, 20) + '...');

        console.log('AuthCallback: Calling backend to create session...');
        const response = await axios.post(
          `${API}/auth/session`,
          { session_id: sessionId },
          { withCredentials: true }
        );

        console.log('AuthCallback: Session created successfully:', response.data);

        // Set user in shared auth context
        login(response.data);

        // Clear the hash from URL and navigate to dashboard
        window.history.replaceState(null, '', window.location.pathname);
        navigate('/dashboard', { replace: true });
      } catch (error) {
        console.error('AuthCallback: Auth error:', error);
        console.error('AuthCallback: Error details:', error.response?.data);
        navigate('/', { replace: true });
      }
    };

    processSession();
  }, [navigate, login]);

  return (
    <div className="flex items-center justify-center min-h-screen" data-testid="auth-callback-loading">
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
        <p className="text-muted-foreground">Signing you in...</p>
      </div>
    </div>
  );
}
