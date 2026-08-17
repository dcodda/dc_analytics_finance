/**
 * Módulo de Autenticación con Cookies HttpOnly y Bearer Tokens para Mis Finanzas (DC Analytics)
 */

const AUTH_TOKEN_KEY = 'mis_finanzas_token';
const AUTH_USER_KEY = 'mis_finanzas_username';

const Auth = {
    getToken() {
        return localStorage.getItem(AUTH_TOKEN_KEY);
    },

    setSession(token, username) {
        if (token) localStorage.setItem(AUTH_TOKEN_KEY, token);
        if (username) localStorage.setItem(AUTH_USER_KEY, username);
    },

    clearSession() {
        localStorage.removeItem(AUTH_TOKEN_KEY);
        localStorage.removeItem(AUTH_USER_KEY);
    },

    getUsername() {
        return localStorage.getItem(AUTH_USER_KEY) || 'Usuario';
    },

    getAuthHeaders() {
        const token = this.getToken();
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    },

    async checkAuth(requireAuth = true) {
        const path = window.location.pathname;

        try {
            // Se envía credentials: 'same-origin' para incluir la cookie HttpOnly
            const response = await fetch('/api/auth/me', {
                headers: this.getAuthHeaders(),
                credentials: 'same-origin'
            });

            if (!response.ok) {
                this.clearSession();
                if (requireAuth && path !== '/login' && path !== '/register') {
                    window.location.href = '/login';
                }
                return null;
            }

            const user = await response.json();
            localStorage.setItem(AUTH_USER_KEY, user.username);

            if (!requireAuth && (path === '/login' || path === '/register')) {
                window.location.href = '/dashboard';
            }
            return user;
        } catch (error) {
            console.error('Error al verificar sesión:', error);
            if (requireAuth && path !== '/login' && path !== '/register') {
                this.clearSession();
                window.location.href = '/login';
            }
            return null;
        }
    },

    async login(username, password) {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'same-origin',
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || 'Error al iniciar sesión');
        }

        this.setSession(data.access_token, data.username);
        return data;
    },

    async register(username, password) {
        const response = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();
        if (!response.ok) {
            let errorMsg = data.detail;
            if (Array.isArray(data.detail)) {
                errorMsg = data.detail.map(err => err.msg).join(' ');
            }
            throw new Error(errorMsg || 'Error en el registro');
        }

        // Iniciar sesión automáticamente tras el registro
        return await this.login(username, password);
    },

    async logout() {
        try {
            await fetch('/api/auth/logout', {
                method: 'POST',
                credentials: 'same-origin',
                headers: this.getAuthHeaders()
            });
        } catch (error) {
            console.error('Error durante la llamada a logout:', error);
        } finally {
            this.clearSession();
            window.location.href = '/login';
        }
    }
};
