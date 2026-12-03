import 'package:material_ui/material_ui.dart';

/// Semantic icon registry (D-024). Material rounded icons only: no SVG and
/// no other families. Name icons by meaning, not by glyph.
abstract final class AppIcons {
  // Navigation
  static const home = Icons.home_rounded;
  static const homeOutlined = Icons.home_outlined;
  static const schedule = Icons.calendar_month_rounded;
  static const scheduleOutlined = Icons.calendar_month_outlined;
  static const scan = Icons.document_scanner_rounded;
  static const scanOutlined = Icons.document_scanner_outlined;
  static const history = Icons.history_rounded;
  static const profile = Icons.person_rounded;
  static const profileOutlined = Icons.person_outline_rounded;
  static const patients = Icons.groups_rounded;
  static const patientsOutlined = Icons.groups_outlined;
  static const alerts = Icons.notifications_rounded;
  static const alertsOutlined = Icons.notifications_none_rounded;

  // Dose status
  static const taken = Icons.check_circle_rounded;
  static const due = Icons.alarm_rounded;
  static const upcoming = Icons.schedule_rounded;
  static const missed = Icons.cancel_rounded;
  static const skipped = Icons.redo_rounded;
  static const needsReview = Icons.rate_review_rounded;

  // Feedback
  static const info = Icons.info_rounded;
  static const infoOutlined = Icons.info_outline_rounded;
  static const warning = Icons.warning_amber_rounded;
  static const error = Icons.error_outline_rounded;
  static const demo = Icons.science_rounded;
  static const retry = Icons.refresh_rounded;
  static const empty = Icons.inbox_rounded;
  static const imagePlaceholder = Icons.image_outlined;

  // Forms
  static const showSecret = Icons.visibility_rounded;
  static const hideSecret = Icons.visibility_off_rounded;

  // Actions
  static const camera = Icons.photo_camera_rounded;
  static const gallery = Icons.photo_library_rounded;
  static const add = Icons.add_rounded;
  static const remove = Icons.delete_outline_rounded;
  static const zoom = Icons.zoom_in_rounded;
  static const snooze = Icons.snooze_rounded;
  static const undo = Icons.undo_rounded;
  static const next = Icons.chevron_right_rounded;
  static const close = Icons.close_rounded;
  static const markAllRead = Icons.done_all_rounded;

  // Content
  static const medicine = Icons.medication_rounded;
  static const prescription = Icons.description_rounded;
  static const meal = Icons.restaurant_rounded;
  static const time = Icons.access_time_rounded;
  static const patient = Icons.person_rounded;
  static const caregiver = Icons.supervisor_account_rounded;
  static const morning = Icons.wb_twilight_rounded;
  static const afternoon = Icons.light_mode_rounded;
  static const evening = Icons.wb_cloudy_rounded;
  static const night = Icons.bedtime_rounded;
  static const allDone = Icons.celebration_rounded;
}
