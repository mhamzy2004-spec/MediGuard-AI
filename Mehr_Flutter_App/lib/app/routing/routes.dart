/// Route paths (ui_plan.md §6). Use these, never string literals.
abstract final class Routes {
  /// Shown while the saved session is restored.
  static const starting = '/';
  static const login = '/login';
  static const signup = '/signup';

  // Patient tabs (D-040)
  static const home = '/home';
  static const schedule = '/schedule';
  static const scan = '/scan';
  static const scanMedicine = '/scan/medicine';
  static const scanPrescription = '/scan/prescription';
  static const scanReview = '/scan/review';
  static const profile = '/profile';

  // Caregiver tabs
  static const caregiverHome = '/cg/home';
  static const caregiverPatients = '/cg/patients';
  static const caregiverAlerts = '/cg/alerts';
  static const caregiverProfile = '/cg/profile';

  // Development only
  static const componentGallery = '/dev/components';

  static const authRoutes = {login, signup};

  // Detail screens open inside the current tab so the tab bar stays
  // visible (D-036). Use with `context.pushInTab`.
  static const notifications = 'notifications';
  static String dose(String id) => 'dose/$id';

  /// [result] is a `DoseResult` name: taken, skipped or snoozed.
  static String doseResult(String id, String result) =>
      'dose/$id/done?result=$result';

  /// The tab root of a location: `/schedule/dose/x` → `/schedule`.
  static String tabRoot(String path) {
    final segments = Uri.parse(path).pathSegments;
    if (segments.isEmpty) return home;
    return segments.first == 'cg' && segments.length > 1
        ? '/cg/${segments[1]}'
        : '/${segments.first}';
  }
}
