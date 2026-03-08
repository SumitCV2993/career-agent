import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { SnackbarProvider } from 'notistack';

import Dashboard from './pages/Dashboard';
import ProfileSetup from './pages/ProfileSetup';
import LinkedInAuth from './pages/LinkedInAuth';
import TaskConfig from './pages/TaskConfig';
import DailyReport from './pages/DailyReport';
import NetworkStats from './pages/NetworkStats';
import Layout from './components/Layout';

const theme = createTheme({
    palette: {
        primary: {
            main: '#0A66C2', // LinkedIn blue
        },
        secondary: {
            main: '#DC4A39', // Accent color
        },
    },
    typography: {
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    },
    components: {
        MuiButton: {
            styleOverrides: {
                root: {
                    textTransform: 'none',
                    borderRadius: 8,
                },
            },
        },
        MuiCard: {
            styleOverrides: {
                root: {
                    borderRadius: 12,
                    boxShadow: '0 4px 12px rgba(0,0,0,0.05)',
                },
            },
        },
    },
});

function App() {
    return (
        <ThemeProvider theme={theme}>
            <CssBaseline />
            <SnackbarProvider maxSnack={3} anchorOrigin={{ vertical: 'top', horizontal: 'right' }}>
                <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
                    <Layout>
                        <Routes>
                            <Route path="/" element={<Navigate to="/dashboard" replace />} />
                            <Route path="/dashboard" element={<Dashboard />} />
                            <Route path="/profile-setup" element={<ProfileSetup />} />
                            <Route path="/linkedin-auth" element={<LinkedInAuth />} />
                            <Route path="/task-config" element={<TaskConfig />} />
                            <Route path="/daily-report" element={<DailyReport />} />
                            <Route path="/network-stats" element={<NetworkStats />} />
                        </Routes>
                    </Layout>
                </Router>
            </SnackbarProvider>
        </ThemeProvider>
    );
}

export default App;