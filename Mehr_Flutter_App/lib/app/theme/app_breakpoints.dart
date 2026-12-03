import 'package:material_ui/material_ui.dart';

import 'app_spacing.dart';

/// Window size classes (D-022). Page padding 20 on phones, 24 on tablets
/// (redesign brief §3).
enum WindowSize {
  compact,
  medium,
  expanded;

  static WindowSize fromWidth(double width) {
    if (width < 600) return WindowSize.compact;
    if (width < 1024) return WindowSize.medium;
    return WindowSize.expanded;
  }

  double get pagePadding => switch (this) {
    WindowSize.compact => AppSpacing.lg,
    WindowSize.medium => AppSpacing.xl,
    WindowSize.expanded => AppSpacing.xxl,
  };
}

extension WindowSizeContext on BuildContext {
  WindowSize get windowSize =>
      WindowSize.fromWidth(MediaQuery.sizeOf(this).width);
}
