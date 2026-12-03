import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/providers/dose_providers.dart';
import '../dose_result.dart';
import '../widgets/dose_actions_panel.dart';
import '../widgets/dose_details_card.dart';

/// S20 Medication reminder (doc/UI_DESIGN_SPEC.md §10): the dose's
/// prescribed details and the three responses. Pill verification is added
/// with medicine scanning in batch D and will never block "Mark as taken".
class DoseReminderScreen extends ConsumerWidget {
  const DoseReminderScreen({super.key, required this.doseId});

  final String doseId;

  static String heading(DoseStatus status) => switch (status) {
    DoseStatus.due => 'Time to take your medicine',
    DoseStatus.upcoming => 'Coming up',
    DoseStatus.missed => 'This dose has no response',
    DoseStatus.taken => 'Dose taken',
    DoseStatus.skipped => 'Dose skipped',
  };

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dose = ref.watch(doseProvider(doseId));
    void close() => context.go(Routes.home);
    void showResult(DoseResult result) =>
        context.replaceInTab(Routes.doseResult(doseId, result.name));

    return switch (dose) {
      AsyncData(:final value) => AppScaffold(
        onClose: close,
        title: heading(value.status),
        demoReason: 'Your response is saved on this device only for now.',
        maxWidth: AppSizes.maxFormWidth,
        bottomAction: DoseActionsPanel(dose: value, onDone: showResult),
        body: DoseDetailsCard(dose: value),
      ),
      AsyncError() => AppScaffold(
        onClose: close,
        title: 'Dose not found',
        scrollable: false,
        body: ErrorView(
          title: "We couldn't find this dose",
          message: 'It may have been removed from your schedule. Go back and pick it again.',
          onRetry: () => ref.invalidate(doseProvider(doseId)),
        ),
      ),
      _ => const AppScaffold(
        scrollable: false,
        body: LoadingView(label: 'Loading dose'),
      ),
    };
  }
}
