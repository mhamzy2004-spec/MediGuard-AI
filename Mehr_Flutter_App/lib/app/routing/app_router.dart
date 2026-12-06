import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/widgets/layout/nav_item.dart';
import '../../core/widgets/layout/responsive_shell.dart';

import '../../features/auth/presentation/providers/session_provider.dart';
import '../../features/auth/presentation/screens/login_screen.dart';
import '../../features/auth/presentation/screens/signup_screen.dart';

import '../../features/caregiver/presentation/screens/caregiver_dashboard_screen.dart';
import '../../features/caregiver/presentation/screens/linked_patients_screen.dart';

import '../../features/dashboard/presentation/screens/dashboard_screen.dart';
import '../../features/notifications/presentation/screens/notifications_screen.dart';

import '../../features/prescription/presentation/screens/review_prescription_screen.dart';
import '../../features/prescription/presentation/screens/scan_selection_screen.dart';
import '../../features/prescription/presentation/screens/scan_prescription_screen.dart';

import '../../features/recognition/presentation/screens/medicine_scan_screen.dart';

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

/// App navigation: authentication screens, patient shell
/// and caregiver shell.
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
      // Authentication routes.
      _page(Routes.starting, (_) => const StartingScreen()),

      _page(Routes.login, (_) => const LoginScreen()),

      _page(Routes.signup, (_) => const SignupScreen()),

      // Patient navigation shell.
      _shell(NavItems.patient, [
        _tab(Routes.home, (_) => const DashboardScreen()),

        _tab(Routes.schedule, (_) => const MedicationCalendarScreen()),

        // AI scanner selection and live recognition.
        _tab(Routes.scan, (_) => const ScanSelectionScreen(), [
          // Medicine packaging recognition.
          _page('medicine', (_) => const MedicineScanScreen()),

          // Prescription capture and OCR extraction.
          _page('prescription', (_) => const ScanPrescriptionScreen()),

          // Review and save extracted prescription.
          _page('review', (_) => const ReviewPrescriptionScreen()),
        ]),

        _tab(Routes.profile, (_) => const ProfileScreen()),
      ]),

      // Caregiver navigation shell.
      _shell(NavItems.caregiver, [
        // Caregiver Home Dashboard.
        _branch(
          _page(Routes.caregiverHome, (_) => const CaregiverDashboardScreen()),
        ),

        // Caregiver Patients.
        _branch(
          _page(Routes.caregiverPatients, (_) => const LinkedPatientsScreen()),
        ),

        // Caregiver Alerts.
        _caregiverTab(Routes.caregiverAlerts, 'Alerts'),

        // Caregiver Profile.
        _branch(_page(Routes.caregiverProfile, (_) => const ProfileScreen())),
      ]),

      // Development-only component gallery.
      if (kDebugMode)
        _page(Routes.componentGallery, (_) => const ComponentGalleryScreen()),
    ],
  );
});

/// Detail screens available inside every patient tab.
/// Each route object can only have one parent.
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

// Standard application page.
GoRoute _page(
  String path,
  Widget Function(GoRouterState) build, [
  List<RouteBase> routes = const [],
]) => GoRoute(path: path, builder: (_, state) => build(state), routes: routes);

// Create a navigation branch.
StatefulShellBranch _branch(GoRoute route) =>
    StatefulShellBranch(routes: [route]);

// Patient tab with detail screens.
StatefulShellBranch _tab(
  String path,
  Widget Function(GoRouterState) build, [
  List<RouteBase> routes = const [],
]) => _branch(_page(path, build, [...routes, ..._details()]));

// Temporary placeholder for unfinished caregiver screens.
StatefulShellBranch _caregiverTab(String path, String title) =>
    _branch(_page(path, (_) => PendingScreen(title: title, batch: 'E')));

// Shared responsive navigation shell.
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
