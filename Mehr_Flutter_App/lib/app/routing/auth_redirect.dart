import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../features/auth/data/user.dart';
import 'routes.dart';

/// Where to send someone given their session (D-005), or null to stay.
///
/// - Restoring: the starting screen.
/// - Signed out: login (sign-up is allowed).
/// - Signed in: away from the auth and starting screens to their home.
String? authRedirect(AsyncValue<User?> session, String location) {
  final isAuthRoute = Routes.authRoutes.contains(location);
  if (!session.hasValue) {
    return location == Routes.starting ? null : Routes.starting;
  }
  final user = session.value;
  if (user == null) return isAuthRoute ? null : Routes.login;
  if (isAuthRoute || location == Routes.starting) return homeFor(user.role);
  return null;
}

String homeFor(UserRole role) =>
    role == UserRole.caregiver ? Routes.caregiverHome : Routes.home;
