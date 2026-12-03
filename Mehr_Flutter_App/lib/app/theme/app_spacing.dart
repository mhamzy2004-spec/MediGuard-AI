/// Spacing scale on an 8 pt rhythm (8 / 16 / 24 / 32) with 4, 12 and 20 as
/// half steps, radii and component sizes (redesign brief §3, D-041).
abstract final class AppSpacing {
  static const double xxs = 4;
  static const double xs = 8;
  static const double sm = 12;
  static const double md = 16;
  static const double lg = 20;
  static const double xl = 24;
  static const double xxl = 32;
  static const double xxxl = 48;
}

abstract final class AppRadius {
  /// Text fields.
  static const double control = 12;
  static const double button = 14;
  static const double card = 16;
  static const double sheet = 24;
  static const double pill = 999;
}

abstract final class AppSizes {
  /// Buttons and text fields.
  static const double controlHeight = 56;

  /// The smallest touch target for anything interactive.
  static const double minTarget = 48;
  static const double maxButtonWidth = 440;
  static const double maxAuthWidth = 440;
  static const double maxFormWidth = 640;
  static const double maxContentWidth = 1040;
}
