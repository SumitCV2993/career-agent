import React, { useState, useEffect } from 'react';
import {
    Grid,
    Card,
    CardContent,
    Typography,
    Box,
    Button,
    LinearProgress,
    Chip,
    IconButton,
    Avatar,
    List,
    ListItem,
    ListItemText,
    ListItemAvatar,
    Divider,
} from '@mui/material';
import {
    TrendingUp,
    People,
    Work,
    ThumbUp,
    Timeline,
    Settings,
    Refresh,
    LinkedIn,
    ChevronRight,
    Visibility,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import axios from 'axios';

interface DashboardStats {
    profileViews: number;
    newConnections: number;
    jobApplications: number;
    engagements: number;
    weeklyActivity: { day: string; views: number; connections: number }[];
    recentActivities: { type: string; description: string; time: string }[];
    jobRecommendations: { title: string; company: string; match: number }[];
}

const Dashboard: React.FC = () => {
    const navigate = useNavigate();
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [loading, setLoading] = useState(true);
    const [userProfile, setUserProfile] = useState<any>(null);

    useEffect(() => {
        fetchDashboardData();
        checkProfileStatus();
    }, []);

    const checkProfileStatus = () => {
        const profile = localStorage.getItem('userProfile');
        if (profile) {
            setUserProfile(JSON.parse(profile));
        }
    };

    const fetchDashboardData = async () => {
        try {
            setLoading(true);
            const userId = localStorage.getItem('userId');

            // In production, replace with actual API calls
            // const response = await axios.get(`http://localhost:8000/api/network/stats/${userId}`);

            // Mock data for demonstration
            const mockStats: DashboardStats = {
                profileViews: 124,
                newConnections: 18,
                jobApplications: 7,
                engagements: 43,
                weeklyActivity: [
                    { day: 'Mon', views: 15, connections: 2 },
                    { day: 'Tue', views: 22, connections: 3 },
                    { day: 'Wed', views: 18, connections: 4 },
                    { day: 'Thu', views: 25, connections: 5 },
                    { day: 'Fri', views: 30, connections: 3 },
                    { day: 'Sat', views: 8, connections: 1 },
                    { day: 'Sun', views: 6, connections: 0 },
                ],
                recentActivities: [
                    { type: 'connection', description: 'Connected with Sarah Chen, Senior Engineer at Google', time: '2 hours ago' },
                    { type: 'view', description: 'Your profile was viewed by 5 recruiters', time: '5 hours ago' },
                    { type: 'application', description: 'Applied to Senior Developer role at Microsoft', time: '1 day ago' },
                    { type: 'engagement', description: 'Your comment on AI post got 12 likes', time: '2 days ago' },
                ],
                jobRecommendations: [
                    { title: 'Senior Software Engineer', company: 'Google', match: 95 },
                    { title: 'Tech Lead', company: 'Microsoft', match: 88 },
                    { title: 'Staff Engineer', company: 'Amazon', match: 82 },
                    { title: 'Engineering Manager', company: 'Meta', match: 79 },
                ],
            };

            setStats(mockStats);
        } catch (error) {
            console.error('Error fetching dashboard data:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <Box sx={{ width: '100%', mt: 4 }}>
                <LinearProgress />
                <Typography sx={{ mt: 2, textAlign: 'center' }}>Loading your dashboard...</Typography>
            </Box>
        );
    }

    if (!userProfile) {
        return (
            <Box sx={{ textAlign: 'center', mt: 8 }}>
                <LinkedIn sx={{ fontSize: 80, color: 'primary.main', mb: 2 }} />
                <Typography variant="h4" gutterBottom>
                    Welcome to LinkedIn Career Agent
                </Typography>
                <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
                    Let's set up your profile to start automating your networking
                </Typography>
                <Button
                    variant="contained"
                    size="large"
                    onClick={() => navigate('/profile-setup')}
                    endIcon={<ChevronRight />}
                >
                    Get Started
                </Button>
            </Box>
        );
    }

    return (
        <Box>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Typography variant="h4" component="h1">
                    Dashboard
                </Typography>
                <Box>
                    <IconButton onClick={fetchDashboardData} sx={{ mr: 1 }}>
                        <Refresh />
                    </IconButton>
                    <Button
                        variant="outlined"
                        startIcon={<Settings />}
                        onClick={() => navigate('/task-config')}
                    >
                        Configure
                    </Button>
                </Box>
            </Box>

            <Grid container spacing={3}>
                {/* Stats Cards */}
                <Grid item xs={12} sm={6} md={3}>
                    <Card>
                        <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                                <Avatar sx={{ bgcolor: 'primary.light', mr: 2 }}>
                                    <People />
                                </Avatar>
                                <Typography color="text.secondary" variant="body2">
                                    Profile Views
                                </Typography>
                            </Box>
                            <Typography variant="h4" component="div">
                                {stats?.profileViews}
                            </Typography>
                            <Typography variant="body2" color="success.main" sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                                <TrendingUp sx={{ fontSize: 16, mr: 0.5 }} />
                                +12% from last week
                            </Typography>
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                    <Card>
                        <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                                <Avatar sx={{ bgcolor: 'success.light', mr: 2 }}>
                                    <People />
                                </Avatar>
                                <Typography color="text.secondary" variant="body2">
                                    New Connections
                                </Typography>
                            </Box>
                            <Typography variant="h4" component="div">
                                {stats?.newConnections}
                            </Typography>
                            <Typography variant="body2" color="success.main" sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                                <TrendingUp sx={{ fontSize: 16, mr: 0.5 }} />
                                +5 this week
                            </Typography>
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                    <Card>
                        <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                                <Avatar sx={{ bgcolor: 'warning.light', mr: 2 }}>
                                    <Work />
                                </Avatar>
                                <Typography color="text.secondary" variant="body2">
                                    Job Applications
                                </Typography>
                            </Box>
                            <Typography variant="h4" component="div">
                                {stats?.jobApplications}
                            </Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                                3 interviews scheduled
                            </Typography>
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} sm={6} md={3}>
                    <Card>
                        <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                                <Avatar sx={{ bgcolor: 'secondary.light', mr: 2 }}>
                                    <ThumbUp />
                                </Avatar>
                                <Typography color="text.secondary" variant="body2">
                                    Engagements
                                </Typography>
                            </Box>
                            <Typography variant="h4" component="div">
                                {stats?.engagements}
                            </Typography>
                            <Typography variant="body2" color="success.main" sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                                <TrendingUp sx={{ fontSize: 16, mr: 0.5 }} />
                                +23% engagement rate
                            </Typography>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Activity Chart */}
                <Grid item xs={12} md={8}>
                    <Card>
                        <CardContent>
                            <Typography variant="h6" gutterBottom>
                                Weekly Activity
                            </Typography>
                            <ResponsiveContainer width="100%" height={300}>
                                <AreaChart data={stats?.weeklyActivity}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="day" />
                                    <YAxis />
                                    <Tooltip />
                                    <Area type="monotone" dataKey="views" stackId="1" stroke="#0A66C2" fill="#0A66C2" fillOpacity={0.3} />
                                    <Area type="monotone" dataKey="connections" stackId="2" stroke="#82ca9d" fill="#82ca9d" fillOpacity={0.3} />
                                </AreaChart>
                            </ResponsiveContainer>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Recent Activity */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: '100%' }}>
                        <CardContent>
                            <Typography variant="h6" gutterBottom>
                                Recent Activity
                            </Typography>
                            <List>
                                {stats?.recentActivities.map((activity, index) => (
                                    <React.Fragment key={index}>
                                        <ListItem alignItems="flex-start" sx={{ px: 0 }}>
                                            <ListItemAvatar>
                                                <Avatar sx={{
                                                    width: 32, height: 32, bgcolor:
                                                        activity.type === 'connection' ? 'success.light' :
                                                            activity.type === 'view' ? 'primary.light' :
                                                                activity.type === 'application' ? 'warning.light' : 'secondary.light'
                                                }}>
                                                    {activity.type === 'connection' && <People sx={{ fontSize: 18 }} />}
                                                    {activity.type === 'view' && <Visibility sx={{ fontSize: 18 }} />}
                                                    {activity.type === 'application' && <Work sx={{ fontSize: 18 }} />}
                                                    {activity.type === 'engagement' && <ThumbUp sx={{ fontSize: 18 }} />}
                                                </Avatar>
                                            </ListItemAvatar>
                                            <ListItemText
                                                primary={activity.description}
                                                secondary={activity.time}
                                                primaryTypographyProps={{ variant: 'body2' }}
                                                secondaryTypographyProps={{ variant: 'caption' }}
                                            />
                                        </ListItem>
                                        {index < stats.recentActivities.length - 1 && <Divider component="li" />}
                                    </React.Fragment>
                                ))}
                            </List>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Job Recommendations */}
                <Grid item xs={12}>
                    <Card>
                        <CardContent>
                            <Typography variant="h6" gutterBottom>
                                Top Job Recommendations
                            </Typography>
                            <Grid container spacing={2}>
                                {stats?.jobRecommendations.map((job, index) => (
                                    <Grid item xs={12} sm={6} md={3} key={index}>
                                        <Card variant="outlined">
                                            <CardContent>
                                                <Typography variant="subtitle1" noWrap>
                                                    {job.title}
                                                </Typography>
                                                <Typography variant="body2" color="text.secondary" gutterBottom>
                                                    {job.company}
                                                </Typography>
                                                <Chip
                                                    label={`${job.match}% Match`}
                                                    size="small"
                                                    color={job.match >= 90 ? 'success' : job.match >= 80 ? 'primary' : 'default'}
                                                    sx={{ mt: 1 }}
                                                />
                                                <Button
                                                    size="small"
                                                    sx={{ mt: 1, display: 'block' }}
                                                    onClick={() => window.open('https://linkedin.com/jobs', '_blank')}
                                                >
                                                    View Job
                                                </Button>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                ))}
                            </Grid>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Box>
    );
};

export default Dashboard;