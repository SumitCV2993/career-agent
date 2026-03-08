import React, { useState } from 'react';
import {
    Box,
    Card,
    CardContent,
    Typography,
    TextField,
    Button,
    Stepper,
    Step,
    StepLabel,
    Grid,
    Chip,
    Autocomplete,
    FormControl,
    InputLabel,
    Select,
    MenuItem,
    Slider,
    Alert,
    LinearProgress,
    List,
    ListItem,
    ListItemText
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useForm, Controller, SubmitHandler } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import axios from 'axios';

const steps = ['Personal Info', 'Skills & Experience', 'Career Goals', 'Review'];

const schema = yup.object({
    fullName: yup.string().required('Full name is required'),
    email: yup.string().email('Invalid email').required('Email is required'),
    currentRole: yup.string().required('Current role is required'),
    experienceYears: yup.number().min(0).max(50).required(),
    location: yup.string().required('Location is required'),
    linkedinUrl: yup.string().test('is-url', 'Invalid URL', value => !value || yup.string().url().isValidSync(value)),
});

interface ProfileFormData {
    fullName: string;
    email: string;
    currentRole: string;
    skills: string[];
    experienceYears: number;
    targetRoles: string[];
    industries: string[];
    location: string;
    linkedinUrl: string;
    openaiApiKey: string;
}

const commonSkills = [
    'Python', 'JavaScript', 'React', 'Node.js', 'Java', 'C++', 'AWS',
    'Docker', 'Kubernetes', 'SQL', 'MongoDB', 'TypeScript', 'Go',
    'Machine Learning', 'Data Science', 'DevOps', 'Agile', 'Leadership'
];

const commonIndustries = [
    'Technology', 'Finance', 'Healthcare', 'E-commerce', 'Consulting',
    'Education', 'Manufacturing', 'Media', 'Telecommunications'
];

const ProfileSetup: React.FC = () => {
    const navigate = useNavigate();
    const [activeStep, setActiveStep] = useState(0);
    const [loading, setLoading] = useState(false);
    const [roadmap, setRoadmap] = useState<any>(null);

    const { control, handleSubmit, watch, setValue, trigger, formState: { errors } } = useForm<ProfileFormData>({
        defaultValues: {
            fullName: '',
            email: '',
            currentRole: '',
            skills: [],
            experienceYears: 5,
            targetRoles: [],
            industries: [],
            location: '',
            linkedinUrl: '',
            openaiApiKey: '',
        },
        shouldUnregister: false,
        resolver: yupResolver(schema) as any
    });

    const watchedSkills = watch('skills');
    const watchedTargetRoles = watch('targetRoles');
    const watchedIndustries = watch('industries');

    const handleNext = async () => {
        let isStepValid = true;
        if (activeStep === 0) {
            isStepValid = await trigger(['fullName', 'email', 'currentRole', 'location', 'linkedinUrl']);
        } else if (activeStep === 1) {
            isStepValid = await trigger(['experienceYears', 'skills']);
        } else if (activeStep === 2) {
            isStepValid = await trigger(['targetRoles', 'industries', 'openaiApiKey']);
        }

        if (isStepValid) {
            setActiveStep((prev) => prev + 1);
        }
    };

    const handleBack = () => {
        setActiveStep((prev) => prev - 1);
    };

    const onSubmit: SubmitHandler<ProfileFormData> = async (data) => {
        try {
            setLoading(true);

            // Save to localStorage for demo
            localStorage.setItem('userProfile', JSON.stringify(data));

            // In production, send to backend
            const response = await axios.post('http://localhost:8000/api/profile/create', data);
            
            if (response.data && response.data.user_id) {
               localStorage.setItem('userId', response.data.user_id);
               setRoadmap(response.data.roadmap);
            }
        } catch (error: any) {
            console.error('Error saving profile:', error);
            alert("Error generating roadmap. Backend might not be running or OpenAI API key is missing/invalid.");
        } finally {
            setLoading(false);
        }
    };

    const handleContinue = () => {
        navigate('/linkedin-auth');
    };

    const getStepContent = (step: number) => {
        switch (step) {
            case 0:
                return (
                    <Grid container spacing={3}>
                        <Grid item xs={12}>
                            <Controller
                                name="fullName"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="Full Name"
                                        fullWidth
                                        error={!!errors.fullName}
                                        helperText={errors.fullName?.message}
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="email"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="Email"
                                        type="email"
                                        fullWidth
                                        error={!!errors.email}
                                        helperText={errors.email?.message}
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="currentRole"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="Current Role"
                                        fullWidth
                                        error={!!errors.currentRole}
                                        helperText={errors.currentRole?.message}
                                        placeholder="e.g., Senior Software Engineer"
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="location"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="Location"
                                        fullWidth
                                        error={!!errors.location}
                                        helperText={errors.location?.message}
                                        placeholder="e.g., San Francisco, CA"
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="linkedinUrl"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="LinkedIn Profile URL (Optional)"
                                        fullWidth
                                        error={!!errors.linkedinUrl}
                                        helperText={errors.linkedinUrl?.message}
                                        placeholder="https://www.linkedin.com/in/username"
                                    />
                                )}
                            />
                        </Grid>
                    </Grid>
                );

            case 1:
                return (
                    <Grid container spacing={3}>
                        <Grid item xs={12}>
                            <Typography variant="subtitle2" gutterBottom>
                                Years of Experience
                            </Typography>
                            <Controller
                                name="experienceYears"
                                control={control}
                                render={({ field }) => (
                                    <Slider
                                        {...field}
                                        value={typeof field.value === 'number' ? field.value : 0}
                                        onChange={(_, value) => field.onChange(value)}
                                        min={0}
                                        max={30}
                                        marks={[
                                            { value: 0, label: '0' },
                                            { value: 10, label: '10' },
                                            { value: 20, label: '20' },
                                            { value: 30, label: '30' },
                                        ]}
                                        valueLabelDisplay="auto"
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="skills"
                                control={control}
                                render={({ field }) => (
                                    <Autocomplete
                                        multiple
                                        options={commonSkills}
                                        value={field.value}
                                        onChange={(_, newValue) => field.onChange(newValue)}
                                        renderInput={(params) => (
                                            <TextField
                                                {...params}
                                                label="Skills"
                                                placeholder="Add skills"
                                                helperText="Select your key technical skills"
                                            />
                                        )}
                                        renderTags={(value, getTagProps) =>
                                            value.map((option, index) => {
                                                const { key, ...tagProps } = getTagProps({ index });
                                                return <Chip key={key} label={option} {...tagProps} />;
                                            })
                                        }
                                    />
                                )}
                            />
                        </Grid>
                    </Grid>
                );

            case 2:
                return (
                    <Grid container spacing={3}>
                        <Grid item xs={12}>
                            <Controller
                                name="targetRoles"
                                control={control}
                                render={({ field }) => (
                                    <Autocomplete
                                        multiple
                                        freeSolo
                                        options={['Senior Software Engineer', 'Tech Lead', 'Engineering Manager', 'Staff Engineer']}
                                        value={field.value}
                                        onChange={(_, newValue) => field.onChange(newValue)}
                                        renderInput={(params) => (
                                            <TextField
                                                {...params}
                                                label="Target Roles"
                                                placeholder="Add target roles"
                                                helperText="What roles are you targeting?"
                                            />
                                        )}
                                        renderTags={(value, getTagProps) =>
                                            value.map((option, index) => {
                                                const { key, ...tagProps } = getTagProps({ index });
                                                return <Chip key={key} label={option} {...tagProps} />;
                                            })
                                        }
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="industries"
                                control={control}
                                render={({ field }) => (
                                    <Autocomplete
                                        multiple
                                        options={commonIndustries}
                                        value={field.value}
                                        onChange={(_, newValue) => field.onChange(newValue)}
                                        renderInput={(params) => (
                                            <TextField
                                                {...params}
                                                label="Industries"
                                                placeholder="Select industries"
                                                helperText="Which industries interest you?"
                                            />
                                        )}
                                        renderTags={(value, getTagProps) =>
                                            value.map((option, index) => {
                                                const { key, ...tagProps } = getTagProps({ index });
                                                return <Chip key={key} label={option} {...tagProps} />;
                                            })
                                        }
                                    />
                                )}
                            />
                        </Grid>
                        <Grid item xs={12}>
                            <Controller
                                name="openaiApiKey"
                                control={control}
                                render={({ field }) => (
                                    <TextField
                                        {...field}
                                        label="OpenAI API Key (Optional)"
                                        type="password"
                                        fullWidth
                                        helperText="Used for generating personalized messages and insights"
                                    />
                                )}
                            />
                        </Grid>
                    </Grid>
                );

            case 3:
                return (
                    <Box>
                        {loading ? (
                            <Box sx={{ textAlign: 'center', py: 4 }}>
                                <LinearProgress />
                                <Typography sx={{ mt: 2 }}>
                                    Generating your personalized career roadmap...
                                </Typography>
                            </Box>
                        ) : roadmap ? (
                            <Grid container spacing={3}>
                                <Grid item xs={12}>
                                    <Alert severity="success" sx={{ mb: 2 }}>
                                        Profile created successfully! Here's your personalized roadmap.
                                    </Alert>
                                </Grid>
                                <Grid item xs={12}>
                                    <Typography variant="h6" gutterBottom>
                                        Recommended Skill Gaps
                                    </Typography>
                                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 3 }}>
                                        {roadmap.skill_gaps.map((skill: string) => (
                                            <Chip key={skill} label={skill} color="primary" />
                                        ))}
                                    </Box>
                                </Grid>
                                <Grid item xs={12}>
                                    <Typography variant="h6" gutterBottom>
                                        Learning Resources
                                    </Typography>
                                    <List>
                                        {roadmap.learning_resources.map((resource: string) => (
                                            <ListItem key={resource}>
                                                <ListItemText primary={resource} />
                                            </ListItem>
                                        ))}
                                    </List>
                                </Grid>
                                <Grid item xs={12}>
                                    <Typography variant="h6" gutterBottom>
                                        6-Month Milestones
                                    </Typography>
                                    <Stepper orientation="vertical" activeStep={-1}>
                                        {roadmap.monthly_milestones.map((milestone: string) => (
                                            <Step key={milestone}>
                                                <StepLabel>{milestone}</StepLabel>
                                            </Step>
                                        ))}
                                    </Stepper>
                                </Grid>
                            </Grid>
                        ) : (
                            <Box sx={{ textAlign: 'center', py: 4 }}>
                                <Typography variant="body1" color="text.secondary">
                                    Review your information and click Submit to generate your roadmap.
                                </Typography>
                            </Box>
                        )}
                    </Box>
                );

            default:
                return 'Unknown step';
        }
    };

    return (
        <Box sx={{ maxWidth: 800, mx: 'auto', mt: 4 }}>
            <Card>
                <CardContent>
                    <Typography variant="h5" gutterBottom align="center">
                        Set Up Your Profile
                    </Typography>
                    <Typography variant="body2" color="text.secondary" align="center" sx={{ mb: 4 }}>
                        Tell us about yourself so we can personalize your experience
                    </Typography>

                    <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
                        {steps.map((label) => (
                            <Step key={label}>
                                <StepLabel>{label}</StepLabel>
                            </Step>
                        ))}
                    </Stepper>

                    <form onSubmit={(e) => e.preventDefault()}>
                        {getStepContent(activeStep)}

                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4 }}>
                            <Button
                                disabled={activeStep === 0}
                                onClick={handleBack}
                            >
                                Back
                            </Button>
                            <Box>
                                {activeStep === steps.length - 1 ? (
                                    roadmap ? (
                                        <Button
                                            variant="contained"
                                            onClick={handleContinue}
                                        >
                                            Continue to LinkedIn Auth
                                        </Button>
                                    ) : (
                                        <Button
                                            variant="contained"
                                            disabled={loading}
                                            onClick={async () => {
                                                const isValid = await trigger();
                                                if (isValid) {
                                                    onSubmit(watch()); // pass the latest form state since fields are unmounted
                                                } else {
                                                    alert("Please go back and fill out the missing required fields.");
                                                }
                                            }}
                                        >
                                            {loading ? 'Generating...' : 'Submit & Generate Roadmap'}
                                        </Button>
                                    )
                                ) : (
                                    <Button
                                        variant="contained"
                                        onClick={handleNext}
                                        disabled={activeStep === 0 && (!watch('fullName') || !watch('email'))}
                                    >
                                        Next
                                    </Button>
                                )}
                            </Box>
                        </Box>
                    </form>
                </CardContent>
            </Card>
        </Box>
    );
};

export default ProfileSetup;