import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../../auth/data/user.dart';

import '../../data/caregiver_link.dart';
import '../providers/caregiver_provider.dart';

import 'send_link_request_screen.dart';

class LinkedPatientsScreen extends ConsumerStatefulWidget {
  const LinkedPatientsScreen({super.key});

  @override
  ConsumerState<LinkedPatientsScreen> createState() =>
      _LinkedPatientsScreenState();
}

class _LinkedPatientsScreenState extends ConsumerState<LinkedPatientsScreen> {
  bool _isProcessing = false;

  void _refresh() {
    ref.invalidate(linkedPatientsProvider);
    ref.invalidate(sentRequestsProvider);
    ref.invalidate(caregiverDashboardSummaryProvider);
  }

  Future<void> _revoke(CaregiverLink link) async {
    if (_isProcessing) return;

    final confirmed = await showDialog<bool>(
      context: context,

      builder: (dialogContext) => AlertDialog(
        title: Text(
          link.isPending ? 'Cancel request?' : 'Remove linked patient?',
        ),

        content: const Text(
          'This connection will be removed and '
          'cannot currently be reopened.',
        ),

        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('Keep'),
          ),

          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(true),
            child: const Text('Confirm'),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) return;

    setState(() => _isProcessing = true);

    try {
      await ref.read(caregiverActionsProvider).revokeLink(link.id);

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Connection removed successfully.')),
      );
    } catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.toString())));
    } finally {
      if (mounted) {
        setState(() => _isProcessing = false);
      }
    }
  }

  Widget _linkCard(CaregiverLink link) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;

    final statusColor = switch (link.status) {
      LinkStatus.approved => Colors.green,
      LinkStatus.pending => Colors.orange,
      LinkStatus.rejected => scheme.error,
      LinkStatus.revoked => scheme.outline,
    };

    return Padding(
      padding: const EdgeInsets.only(bottom: AppSpacing.md),

      child: AppCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,

          children: [
            Row(
              children: [
                CircleAvatar(
                  backgroundColor: scheme.primaryContainer,
                  child: Icon(
                    Icons.person_outline,
                    color: scheme.onPrimaryContainer,
                  ),
                ),

                const SizedBox(width: AppSpacing.md),

                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,

                    children: [
                      Text(
                        link.patientName ?? 'Patient linking request',
                        style: text.titleMedium,
                      ),

                      Text(
                        link.relationshipType ?? 'Relationship not provided',
                      ),
                    ],
                  ),
                ),

                Chip(
                  label: Text(
                    link.status.label,
                    style: TextStyle(color: statusColor),
                  ),
                ),
              ],
            ),

            if (link.canRevoke) ...[
              const SizedBox(height: AppSpacing.md),

              AppButton(
                label: link.isPending ? 'Cancel Request' : 'Remove Connection',

                variant: AppButtonVariant.secondary,

                onPressed: _isProcessing ? null : () => _revoke(link),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildList(
    AsyncValue<List<CaregiverLink>> state, {
    required String emptyMessage,
    bool excludeApproved = false,
  }) {
    // Do not show cached records during account changes.
    if (state.isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (state.hasError) {
      return AppCard(
        child: Column(
          children: [
            const Text('Unable to load information.'),

            const SizedBox(height: AppSpacing.md),

            AppButton(label: 'Retry', onPressed: _refresh),
          ],
        ),
      );
    }

    final links = (state.value ?? [])
        .where((link) => !excludeApproved || !link.isActive)
        .toList();

    if (links.isEmpty) {
      return AppCard(child: Center(child: Text(emptyMessage)));
    }

    return Column(children: links.map(_linkCard).toList());
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(caregiverSessionProvider);

    if (user == null || user.role != UserRole.caregiver) {
      return const Center(child: Text('Caregiver access required.'));
    }

    final linkedPatients = ref.watch(linkedPatientsProvider);

    final sentRequests = ref.watch(sentRequestsProvider);

    final text = Theme.of(context).textTheme;

    return AppScaffold(
      title: 'My Patients',
      subtitle: 'Manage your patient connections',

      maxWidth: AppSizes.maxContentWidth,

      actions: [
        IconButton(
          tooltip: 'Refresh',
          icon: const Icon(Icons.refresh),
          onPressed: _refresh,
        ),
      ],

      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,

        children: [
          AppButton(
            label: 'Link a Patient',
            icon: Icons.person_add_alt_1_outlined,

            onPressed: () async {
              await Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (_) => const SendLinkRequestScreen(),
                ),
              );

              if (mounted) {
                _refresh();
              }
            },
          ),

          const SizedBox(height: AppSpacing.xl),

          Text('Linked Patients', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          _buildList(linkedPatients, emptyMessage: 'No approved patients yet.'),

          const SizedBox(height: AppSpacing.xl),

          Text('Request History', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          _buildList(
            sentRequests,
            emptyMessage: 'No pending or previous requests.',
            excludeApproved: true,
          ),
        ],
      ),
    );
  }
}
