# Education Portal

A comprehensive web-based education management system with role-based access control for administrators, teachers, and students.

## Features

### 🏠 Landing Page
- Modern, responsive design
- Role-based login and signup options
- Clean, professional interface

### 👨‍💼 Admin Dashboard
- User management (create, edit, delete users)
- Course management and oversight
- System reports and analytics
- Settings configuration
- Complete system oversight

### 👨‍🏫 Teacher Dashboard
- Course creation and management
- Student enrollment tracking
- Assignment creation and grading
- Attendance monitoring
- Grade management
- Personal profile management

### 👨‍🎓 Student Dashboard
- Course enrollment and progress tracking
- Assignment submission and management
- Grade viewing and analysis
- Class schedule management
- Personal profile management
- Learning progress visualization

## Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Custom CSS with responsive design
- **Authentication**: Local Storage (client-side simulation)
- **Icons**: Emoji-based icons for cross-platform compatibility

## File Structure

```
education-portal/
├── index.html              # Main landing page
├── css/
│   └── style.css           # Complete styling for all pages
├── js/
│   ├── auth.js            # Authentication system
│   └── main.js            # General functionality
├── dashboards/
│   ├── admin-dashboard.html    # Administrator interface
│   ├── teacher-dashboard.html  # Teacher interface
│   └── student-dashboard.html  # Student interface
└── README.md              # This file
```

## Getting Started

### Prerequisites
- A modern web browser (Chrome, Firefox, Safari, Edge)
- No server setup required - runs entirely in the browser

### Installation
1. Download or clone the project files
2. Extract to your desired directory
3. Open `index.html` in your web browser

### Default User Accounts
The system comes with three pre-configured accounts for testing:

**Administrator**
- Email: `admin@portal.com`
- Password: `admin123`

**Teacher**
- Email: `teacher@portal.com`
- Password: `teacher123`

**Student**
- Email: `student@portal.com`
- Password: `student123`

## Usage Guide

### 1. Landing Page
- Visit `index.html` to access the main portal
- Choose your role (Admin, Teacher, or Student)
- Click "Login" to access existing accounts or "Sign Up" to create new ones

### 2. Authentication
- **Login**: Use existing credentials or the default accounts above
- **Sign Up**: Create new accounts with email, password, and role selection
- **Security**: Passwords must be at least 6 characters long

### 3. Role-Based Access
Each role has different capabilities and interface:

#### Admin Features:
- View system overview with statistics
- Manage all users (teachers and students)
- Oversee course management
- Generate system reports
- Configure system settings

#### Teacher Features:
- Manage personal courses
- Track student progress and attendance
- Create and grade assignments
- Communicate with students
- View teaching analytics

#### Student Features:
- Enroll in and track course progress
- Submit assignments and view grades
- View class schedules
- Track academic performance
- Manage personal profile

## Responsive Design

The portal is fully responsive and works on:
- ✅ Desktop computers
- ✅ Tablets
- ✅ Mobile phones
- ✅ Various screen sizes

## Browser Compatibility

- ✅ Chrome 60+
- ✅ Firefox 60+
- ✅ Safari 12+
- ✅ Edge 79+

## Features in Detail

### Authentication System
- Client-side authentication simulation
- Role-based access control
- Password validation
- User session management
- Automatic login state checking

### Dashboard Navigation
- Tab-based navigation within dashboards
- Active state indicators
- Responsive navigation for mobile devices
- Consistent UI across all roles

### Data Management
- Local Storage for data persistence
- User profiles and preferences
- Course and assignment data
- Grade tracking and analytics

## Customization

### Adding New Features
1. Modify the appropriate HTML files
2. Add new styles to `css/style.css`
3. Implement functionality in `js/main.js` or `js/auth.js`

### Styling Changes
- All styles are contained in `css/style.css`
- Uses CSS Grid and Flexbox for responsive layouts
- Custom color scheme based on professional blue theme

### Data Structure
User data is stored in Local Storage with this structure:
```javascript
{
  id: number,
  name: string,
  email: string,
  password: string,
  role: 'admin' | 'teacher' | 'student',
  createdAt: ISO date string,
  lastLogin: ISO date string
}
```

## Security Notes

⚠️ **Important**: This is a demonstration/prototype system with client-side authentication only. For production use, implement:
- Server-side authentication
- Password hashing (bcrypt)
- HTTPS encryption
- Input validation and sanitization
- SQL injection protection
- XSS protection

## Future Enhancements

Potential additions for a production version:
- Real backend with database integration
- File upload and management system
- Real-time messaging between users
- Calendar integration
- Email notifications
- Advanced reporting and analytics
- Video conferencing integration
- Mobile app development

## Support

For issues or questions about this education portal:
1. Check that you're using a supported browser
2. Ensure JavaScript is enabled
3. Clear browser cache and Local Storage if experiencing issues
4. Check browser console for error messages

## License

This project is provided as-is for educational and demonstration purposes.

---

**Education Portal** - Empowering learning through technology 🎓
