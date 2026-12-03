import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/state_message.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../../../core/widgets/status/status_kind.dart';
import '../../../schedule/presentation/providers/dose_providers.dart';
import '../dose_result.dart';

/// S21 Medication confirmation: shows what was recorded, with Undo and a
/// way back to today. The same words as the button that was pressed
/// ("Mark as taken" → "Marked as taken").
class DoseResultScreen extends ConsumerWidget {
  const DoseResultScreen({
    super.key,
    required this.doseId,
    required this.result,
  });

  final String doseId;
  final String result;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final parsed = DoseResult.parse(result);
    final dose = ref.watch(doseProvider(doseId)).value;
    if (parsed == null || dose == null) {
      return const AppScaffold(scrollable: false, body: LoadingView());
    }

    final (kind, title) = switch (parsed) {
      DoseResult.taken => (StatusKind.taken, 'Marked as taken'),
      DoseResult.skipped => (StatusKind.skipped, 'Dose skipped'),
      DoseResult.snoozed => (StatusKind.upcoming, 'Reminder snoozed'),
    };
    final colors = kind.colors(context);
    final message = switch (parsed) {
      DoseResult.snoozed when dose.snoozedUntil != null =>
        '${dose.title} will show as due again at ${Formatters.time(context, dose.snoozedUntil!)}.',
      _ when dose.respondedAt != null =>
        '${dose.title}, ${dose.amount}. Recorded at ${Formatters.time(context, dose.respondedAt!)}.',
      _ => dose.title,
    };

    return AppScaffold(
      scrollable: false,
      maxWidth: AppSizes.maxFormWidth,
      bottomAction: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          AppButton(
            label: 'Back to today',
            onPressed: () => context.go(Routes.home),
          ),
          const SizedBox(height: AppSpacing.sm),
          AppButton(
            label: 'Undo',
            icon: AppIcons.undo,
            variant: AppButtonVariant.tertiary,
            onPressed: () async {
              await ref.read(doseActionsProvider).undo(doseId);
              if (context.mounted) context.replaceInTab(Routes.dose(doseId));
            },
          ),
        ],
      ),
      body: Semantics(
        liveRegion: true,
        child: StateMessage(
          icon: kind.icon,
          iconColor: colors.foreground,
          iconBackground: colors.background,
          title: title,
          message: message,
        ),
      ),
    );
  }
}
