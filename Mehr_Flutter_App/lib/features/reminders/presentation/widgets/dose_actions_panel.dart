import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/confirm_sheet.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/providers/dose_providers.dart';
import '../dose_result.dart';
import 'snooze_sheet.dart';

/// Responses to an open dose: Mark as taken, Remind me later, Skip dose
/// (doc/UI_DESIGN_SPEC.md §10). A dose that already has a response offers
/// Undo instead.
class DoseActionsPanel extends ConsumerStatefulWidget {
  const DoseActionsPanel({super.key, required this.dose, required this.onDone});

  final Dose dose;
  final ValueChanged<DoseResult> onDone;

  @override
  ConsumerState<DoseActionsPanel> createState() => _DoseActionsPanelState();
}

class _DoseActionsPanelState extends ConsumerState<DoseActionsPanel> {
  DoseResult? _busy;

  DoseActions get _actions => ref.read(doseActionsProvider);
  String get _id => widget.dose.id;

  Future<void> _run(DoseResult result, Future<void> Function() action) async {
    setState(() => _busy = result);
    try {
      await action();
      widget.onDone(result);
    } finally {
      if (mounted) setState(() => _busy = null);
    }
  }

  Future<void> _snooze() async {
    final delay = await showSnoozeSheet(context);
    if (delay == null) return;
    await _run(DoseResult.snoozed, () => _actions.snooze(_id, delay));
  }

  Future<void> _skip() async {
    final confirmed = await showConfirmSheet(
      context,
      title: 'Skip this dose?',
      message: "It will be recorded as skipped. If you're unsure, ask your doctor or pharmacist.",
      confirmLabel: 'Skip dose',
      cancelLabel: 'Keep dose',
    );
    if (confirmed) await _run(DoseResult.skipped, () => _actions.skip(_id));
  }

  @override
  Widget build(BuildContext context) {
    final busy = _busy != null;

    if (!widget.dose.isOpen) {
      return AppButton(
        label: 'Undo',
        icon: AppIcons.undo,
        variant: AppButtonVariant.secondary,
        onPressed: () => _actions.undo(_id),
      );
    }
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        AppButton(
          label: 'Mark as taken',
          icon: AppIcons.taken,
          isLoading: _busy == DoseResult.taken,
          onPressed: busy
              ? null
              : () => _run(DoseResult.taken, () => _actions.markTaken(_id)),
        ),
        const SizedBox(height: AppSpacing.xs),
        Row(
          children: [
            Expanded(
              child: AppButton(
                label: 'Remind later',
                icon: AppIcons.snooze,
                variant: AppButtonVariant.secondary,
                isLoading: _busy == DoseResult.snoozed,
                onPressed: busy ? null : _snooze,
              ),
            ),
            const SizedBox(width: AppSpacing.xs),
            Expanded(
              child: AppButton(
                label: 'Skip dose',
                variant: AppButtonVariant.secondary,
                isLoading: _busy == DoseResult.skipped,
                onPressed: busy ? null : _skip,
              ),
            ),
          ],
        ),
      ],
    );
  }
}
