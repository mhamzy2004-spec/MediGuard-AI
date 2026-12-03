import '../../core/widgets/layout/nav_item.dart';
import '../theme/app_icons.dart';

/// Tab sets: four patient tabs (D-040) and the caregiver tabs (D-021).
/// Order must match the shell branches in app_router.dart.
abstract final class NavItems {
  static const patient = [
    NavItem(
      label: 'Home',
      icon: AppIcons.homeOutlined,
      selectedIcon: AppIcons.home,
    ),
    NavItem(
      label: 'Schedule',
      icon: AppIcons.scheduleOutlined,
      selectedIcon: AppIcons.schedule,
    ),
    NavItem(
      label: 'Scan',
      icon: AppIcons.scanOutlined,
      selectedIcon: AppIcons.scan,
    ),
    NavItem(
      label: 'Profile',
      icon: AppIcons.profileOutlined,
      selectedIcon: AppIcons.profile,
    ),
  ];

  static const caregiver = [
    NavItem(
      label: 'Home',
      icon: AppIcons.homeOutlined,
      selectedIcon: AppIcons.home,
    ),
    NavItem(
      label: 'Patients',
      icon: AppIcons.patientsOutlined,
      selectedIcon: AppIcons.patients,
    ),
    NavItem(
      label: 'Alerts',
      icon: AppIcons.alertsOutlined,
      selectedIcon: AppIcons.alerts,
    ),
    NavItem(
      label: 'Profile',
      icon: AppIcons.profileOutlined,
      selectedIcon: AppIcons.profile,
    ),
  ];
}
