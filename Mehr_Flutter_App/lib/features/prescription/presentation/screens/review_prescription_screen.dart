import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../providers/scan_providers.dart';
import '../widgets/review_form.dart';

/// S10 Review and edit the reading (doc/UI_DESIGN_SPEC.md §8). Handles the
/// no-photo, reading and failed states; [ReviewForm] does the review.
class ReviewPrescriptionScreen extends ConsumerWidget {
  const ReviewPrescriptionScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final photo = ref.watch(scanPhotoProvider);
    if (photo == null) {
      return AppScaffold(
        title: 'Review prescription',
        scrollable: false,
        body: EmptyState(
          icon: AppIcons.prescription,
          title: 'No prescription photo yet',
          message: 'Take or upload a photo of your prescription first.',
          actionLabel: 'Scan prescription',
          onAction: () => context.go(Routes.scan),
        ),
      );
    }

    return switch (ref.watch(extractionProvider)) {
      AsyncData(:final value) => ReviewForm(photo: photo, extracted: value),
      AsyncError() => AppScaffold(
        title: 'Review prescription',
        scrollable: false,
        body: ErrorView(
          title: "We couldn't read this photo",
          message: 'Try again, or retake the photo in better light.',
          onRetry: () => ref.invalidate(extractionProvider),
        ),
      ),
      _ => const AppScaffold(
        title: 'Review prescription',
        scrollable: false,
        body: LoadingView(label: 'Reading your prescription'),
      ),
    };
  }
}
