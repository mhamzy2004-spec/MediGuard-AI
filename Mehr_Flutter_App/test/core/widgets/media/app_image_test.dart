import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/assets/app_assets.dart';
import 'package:intelligent_medication_assistant/core/widgets/media/app_image.dart';

import '../../../helpers/pump_app.dart';

void main() {
  testWidgets(
    'a missing asset falls back to a placeholder that keeps the alt text',
    (tester) async {
      await tester.pumpApp(
        const AppImage(
          AssetRef('assets/images/missing.png', 'A test image'),
          width: 80,
          height: 80,
        ),
      );
      await tester.pumpAndSettle();

      expect(find.bySemanticsLabel('A test image'), findsOneWidget);
    },
  );

  test('every registered asset has alt text', () {
    const assets = [
      AppAssets.logoMark,
      AppAssets.onboardingScan,
      AppAssets.onboardingReminders,
      AppAssets.onboardingCaregiver,
      AppAssets.samplePrescription,
    ];
    for (final asset in assets) {
      expect(asset.alt.trim(), isNotEmpty, reason: asset.path);
    }
  });
}
