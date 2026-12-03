import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/app/theme/app_icons.dart';
import 'package:intelligent_medication_assistant/core/widgets/fields/app_text_field.dart';
import 'package:intelligent_medication_assistant/core/widgets/fields/password_field.dart';
import 'package:material_ui/material_ui.dart';

import '../../../helpers/pump_app.dart';

void main() {
  testWidgets('needsReview flags the field with text and an icon', (
    tester,
  ) async {
    await tester.pumpApp(
      const AppTextField(label: 'Dosage', needsReview: true),
    );

    expect(find.text('Check this value'), findsOneWidget);
    expect(find.byIcon(AppIcons.needsReview), findsOneWidget);
  });

  testWidgets('shows validation errors after the user edits', (tester) async {
    await tester.pumpApp(
      AppTextField(
        label: 'Email',
        validator: (v) =>
            (v ?? '').contains('@') ? null : 'Enter a valid email address',
      ),
    );

    await tester.enterText(find.byType(TextFormField), 'ayesha');
    await tester.pump();
    expect(find.text('Enter a valid email address'), findsOneWidget);
  });

  testWidgets('password toggle shows and hides the text', (tester) async {
    await tester.pumpApp(const PasswordField(label: 'Password'));

    TextField field() => tester.widget<TextField>(find.byType(TextField));
    expect(field().obscureText, isTrue);

    await tester.tap(find.byTooltip('Show password'));
    await tester.pump();
    expect(field().obscureText, isFalse);
    expect(find.byTooltip('Hide password'), findsOneWidget);
  });
}
