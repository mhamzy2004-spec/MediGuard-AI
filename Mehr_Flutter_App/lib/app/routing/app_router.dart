import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/widgets/layout/nav_item.dart';
import '../../core/widgets/layout/responsive_shell.dart';
import '../../features/auth/presentation/providers/session_provider.dart';
import '../../features/auth/presentation/screens/login_screen.dart';
import '../../features/auth/presentation/screens/signup_screen.dart';
import '../../features/dashboard/presentation/screens/dashboard_screen.dart';
import '../../features/notifications/presentation/screens/notifications_screen.dart';
import '../../features/prescription/presentation/screens/review_prescription_screen.dart';
import '../../features/prescription/presentation/screens/scan_prescription_screen.dart';
import '../../features/profile/presentation/screens/profile_screen.dart';
import '../../features/reminders/presentation/screens/dose_reminder_screen.dart';
import '../../features/reminders/presentation/screens/dose_result_screen.dart';
import '../../features/schedule/presentation/screens/medication_calendar_screen.dart';
import '../dev/component_gallery_screen.dart';
import 'auth_redirect.dart';
import 'nav_items.dart';
import 'pending_screen.dart';
import 'routes.dart';
import 'starting_screen.dart';

/// App navigation (D-005, D-036, D-040): auth screens, then a patient shell
/// and a caregiver shell. Every patient tab carries the detail screens
/// (notifications, dose, confirmation) so the tab bar never disappears.
final appRouterProvider = Provider<GoRouter>((ref) {
  final refresh = ValueNotifier(0);
  ref.listen(sessionProvider, (_, _) => refresh.value++);
  ref.onDispose(refresh.dispose);

  return GoRouter(
    initialLocation: Routes.starting,
    refreshListenable: refresh,
    redirect: (_, state) =>
        authRedirect(ref.read(sessionProvider), state.uri.path),
    routes: [
      _page(Routes.starting, (_) => const StartingScreen()),
      _page(Routes.login, (_) => const LoginScreen()),
      _page(Routes.signup, (_) => const SignupScreen()),
      _shell(NavItems.patient, [
        _tab(Routes.home, (_) => const DashboardScreen()),
        _tab(Routes.schedule, (_) => const MedicationCalendarScreen()),
        _tab(Routes.scan, (_) => const ScanPrescriptionScreen(), [
          _page('review', (_) => const ReviewPrescriptionScreen()),
        ]),
        _tab(Routes.profile, (_) => const ProfileScreen()),
      ]),
      _shell(NavItems.caregiver, [
        _caregiverTab(Routes.caregiverHome, 'Home'),
        _caregiverTab(Routes.caregiverPatients, 'Patients'),
        _caregiverTab(Routes.caregiverAlerts, 'Alerts'),
        _branch(_page(Routes.caregiverProfile, (_) => const ProfileScreen())),
      ]),
      if (kDebugMode)
        _page(Routes.componentGallery, (_) => const ComponentGalleryScreen()),
    ],
  );
});

/// Detail screens available inside every patient tab. A fresh list per
/// tab: each route object can only have one parent.
List<RouteBase> _details() => [
  _page(Routes.notifications, (_) => const NotificationsScreen()),
  GoRoute(
    path: 'dose/:id',
    builder: (_, state) =>
        DoseReminderScreen(doseId: state.pathParameters['id']!),
    routes: [
      GoRoute(
        path: 'done',
        builder: (_, state) => DoseResultScreen(
          doseId: state.pathParameters['id']!,
          result: state.uri.queryParameters['result'] ?? '',
        ),
      ),
    ],
  ),
];

GoRoute _page(
  String path,
  Widget Function(GoRouterState) build, [
  List<RouteBase> routes = const [],
]) => GoRoute(path: path, builder: (_, state) => build(state), routes: routes);

StatefulShellBranch _branch(GoRoute route) =>
    StatefulShellBranch(routes: [route]);

StatefulShellBranch _tab(
  String path,
  Widget Function(GoRouterState) build, [
  List<RouteBase> routes = const [],
]) => _branch(_page(path, build, [...routes, ..._details()]));

StatefulShellBranch _caregiverTab(String path, String title) =>
    _branch(_page(path, (_) => PendingScreen(title: title, batch: 'E')));

StatefulShellRoute _shell(
  List<NavItem> items,
  List<StatefulShellBranch> branches,
) {
  assert(items.length == branches.length, 'One nav item per branch');
  return StatefulShellRoute.indexedStack(
    builder: (context, state, shell) => ResponsiveShell(
      items: items,
      selectedIndex: shell.currentIndex,
      onSelected: (index) =>
          shell.goBranch(index, initialLocation: index == shell.currentIndex),
      child: shell,
    ),
    branches: branches,
  );
}
