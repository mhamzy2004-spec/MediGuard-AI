import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:intelligent_medication_assistant/app/theme/app_breakpoints.dart';
import 'package:intelligent_medication_assistant/app/theme/app_text.dart';
import 'package:intelligent_medication_assistant/app/theme/app_theme.dart';
import 'package:intelligent_medication_assistant/app/theme/app_tokens.dart';

void main() {
  for (final (name, theme) in [
    ('light', AppTheme.light),
    ('dark', AppTheme.dark),
  ]) {
    group('$name theme', () {
      test('uses Inter on the redesign type scale (D-041)', () {
        final text = theme.textTheme;
        expect(text.bodyLarge?.fontFamily, AppText.fontFamily);
        expect(text.headlineSmall?.fontSize, 24);
        expect(text.displaySmall?.fontSize, 32);
        expect(text.titleLarge?.fontSize, 18);
        expect(text.bodyLarge?.fontSize, 16);
        expect(text.bodySmall?.fontSize, greaterThanOrEqualTo(12));
      });

      test('buttons are 56 tall and the tab bar has no pill', () {
        final filled = theme.filledButtonTheme.style!.minimumSize!.resolve({});
        expect(filled!.height, 56);
        expect(theme.navigationBarTheme.indicatorColor, Colors.transparent);
      });

      test('carries the app tokens extension', () {
        expect(theme.extension<AppTokens>(), isNotNull);
      });
    });
  }

  test('window size classes follow the breakpoints', () {
    expect(WindowSize.fromWidth(390), WindowSize.compact);
    expect(WindowSize.fromWidth(599), WindowSize.compact);
    expect(WindowSize.fromWidth(600), WindowSize.medium);
    expect(WindowSize.fromWidth(1023), WindowSize.medium);
    expect(WindowSize.fromWidth(1024), WindowSize.expanded);
  });
}
