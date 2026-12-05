import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../features/auth/data/user.dart';
import 'routes.dart';

/// Authentication and role-based route protection.
String? authRedirect(AsyncValue<User?> session, String location) {
  final isAuthRoute = Routes.authRoutes.contains(location);

  // 1. Session restoration.
  if (session.isLoading) {
    return location == Routes.starting ? null : Routes.starting;
  }

  // 2. Session error.
  if (session.hasError) {
    return isAuthRoute ? null : Routes.login;
  }

  final user = session.value;

  // 3. Unauthenticated user.
  if (user == null) {
    return isAuthRoute ? null : Routes.login;
  }

  // 4. Unsupported roles.
  if (user.role != UserRole.patient && user.role != UserRole.caregiver) {
    return isAuthRoute ? null : Routes.login;
  }

  // 5. Redirect authenticated users away from auth screens.
  if (isAuthRoute || location == Routes.starting) {
    return homeFor(user.role);
  }

  // 6. Identify the current navigation route.
  final tabRoot = Routes.tabRoot(location);

  const patientRoutes = {
    Routes.home,
    Routes.schedule,
    Routes.scan,
    Routes.profile,
  };

  const caregiverRoutes = {
    Routes.caregiverHome,
    Routes.caregiverPatients,
    Routes.caregiverAlerts,
    Routes.caregiverProfile,
  };

  // 7. Patient route protection.
  if (user.role == UserRole.patient) {
    if (!patientRoutes.contains(tabRoot)) {
      return Routes.home;
    }
  }

  // 8. Caregiver route protection.
  if (user.role == UserRole.caregiver) {
    if (!caregiverRoutes.contains(tabRoot)) {
      return Routes.caregiverHome;
    }
  }

  // 9. Authorized navigation.
  return null;
}

/// Return the correct dashboard according to the user role.
String homeFor(UserRole role) =>
    role == UserRole.caregiver ? Routes.caregiverHome : Routes.home;
