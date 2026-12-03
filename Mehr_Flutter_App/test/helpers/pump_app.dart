import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/app/theme/app_theme.dart';
import 'package:intelligent_medication_assistant/core/utils/clock.dart';
import 'package:material_ui/material_ui.dart';

/// A fixed "now" for tests: Thursday 3 December 2026, 1:10 PM.
final testNow = DateTime(2026, 12, 3, 13, 10);

/// Overrides the clock with [testNow].
final fixedClock = clockProvider.overrideWithValue(() => testNow);

/// Pumps [child] inside the real app theme and a ProviderScope at a given
/// logical [width].
extension PumpApp on WidgetTester {
  Future<void> pumpApp(
    Widget child, {
    double width = 390,
    double height = 844,
    bool dark = false,
    double textScale = 1,
    List<Override> overrides = const [],
  }) async {
    view.physicalSize = Size(width, height);
    view.devicePixelRatio = 1;
    addTearDown(view.reset);
    await pumpWidget(
      ProviderScope(
        retry: (_, _) => null,
        overrides: overrides,
        child: MaterialApp(
          theme: dark ? AppTheme.dark : AppTheme.light,
          builder: (context, app) => MediaQuery(
            data: MediaQuery.of(context)
                .copyWith(textScaler: TextScaler.linear(textScale)),
            child: app!,
          ),
          home: Scaffold(body: child),
        ),
      ),
    );
  }
}
