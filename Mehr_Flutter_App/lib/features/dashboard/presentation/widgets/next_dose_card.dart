import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../app/theme/app_text.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/status/status_chip.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/dose_status_ui.dart';
import '../../../schedule/presentation/providers/dose_providers.dart';

/// The one dominant card on Home (D-043): answers "what do I take next?"
/// with the time, medicine, dose and a single primary action.
class NextDoseCard extends ConsumerStatefulWidget {
  const NextDoseCard({super.key, required this.dose, required this.allDone});

  /// Null when nothing is due or upcoming today.
  final Dose? dose;

  /// Every dose today has a response (none missed or still open).
  final bool allDone;

  @override
  ConsumerState<NextDoseCard> createState() => _NextDoseCardState();
}

class _NextDoseCardState extends ConsumerState<NextDoseCard> {
  bool _busy = false;

  Future<void> _markTaken(Dose dose) async {
    final messenger = ScaffoldMessenger.of(context);
    final actions = ref.read(doseActionsProvider);
    setState(() => _busy = true);
    try {
      await actions.markTaken(dose.id);
      // Responses are stored on this device until the server records them
      // (G-02), so say so rather than implying they were synced.
      messenger.showSnackBar(
        SnackBar(
          content: Text('${dose.title} marked as taken. Saved on this device.'),
          action: SnackBarAction(
            label: 'Undo',
            onPressed: () => actions.undo(dose.id),
          ),
        ),
      );
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final dose = widget.dose;
    return AppCard(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: dose == null
          ? _NothingNext(allDone: widget.allDone)
          : _DoseDetails(
              dose: dose,
              busy: _busy,
              onTaken: () => _markTaken(dose),
              onDetails: () => context.pushInTab(Routes.dose(dose.id)),
            ),
    );
  }
}

class _DoseDetails extends StatelessWidget {
  const _DoseDetails({
    required this.dose,
    required this.busy,
    required this.onTaken,
    required this.onDetails,
  });

  final Dose dose;
  final bool busy;
  final VoidCallback onTaken;
  final VoidCallback onDetails;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Wrap(
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: AppSpacing.xs,
          runSpacing: AppSpacing.xxs,
          children: [
            Text(
              'NEXT DOSE',
              style: text.labelMedium?.copyWith(
                color: scheme.secondary,
                letterSpacing: 1,
              ),
            ),
            StatusChip(dose.status.kind, dense: true),
          ],
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(
          Formatters.time(context, dose.scheduledAt),
          style: text.displaySmall?.copyWith(fontFeatures: AppText.tabular),
        ),
        const SizedBox(height: AppSpacing.xxs),
        Text(dose.title, style: text.titleLarge),
        Text(
          [dose.amount, ?dose.meal?.label].join(' · '),
          style: text.bodyLarge?.copyWith(color: text.bodyMedium?.color),
        ),
        const SizedBox(height: AppSpacing.lg),
        AppButton(
          label: 'Mark as taken',
          icon: AppIcons.taken,
          isLoading: busy,
          onPressed: onTaken,
        ),
        const SizedBox(height: AppSpacing.xxs),
        Center(
          child: TextButton(
            onPressed: onDetails,
            child: const Text('View details'),
          ),
        ),
      ],
    );
  }
}

class _NothingNext extends StatelessWidget {
  const _NothingNext({required this.allDone});

  final bool allDone;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;
    return Row(
      children: [
        CircleAvatar(
          radius: 24,
          backgroundColor: scheme.primaryContainer,
          child: Icon(AppIcons.allDone, color: scheme.onPrimaryContainer),
        ),
        const SizedBox(width: AppSpacing.md),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                allDone ? "You're done for today" : 'No more doses today',
                style: text.titleMedium,
              ),
              Text(
                allDone
                    ? 'Every dose today has a response.'
                    : 'Check the dose you missed below.',
                style: text.bodyMedium,
              ),
            ],
          ),
        ),
      ],
    );
  }
}
