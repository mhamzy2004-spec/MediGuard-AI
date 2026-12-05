import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../../auth/data/user.dart';

import '../../data/caregiver_link.dart';
import '../providers/caregiver_provider.dart';

class LinkedCaregiversScreen extends ConsumerStatefulWidget {
  const LinkedCaregiversScreen({super.key});

  @override
  ConsumerState<LinkedCaregiversScreen> createState() =>
      _LinkedCaregiversScreenState();
}

class _LinkedCaregiversScreenState
    extends ConsumerState<LinkedCaregiversScreen> {
  bool _isProcessing = false;

  void _refresh() {
    ref.invalidate(receivedRequestsProvider);
    ref.invalidate(linkedCaregiversProvider);
  }

  Future<void> _performAction(CaregiverLink link, String action) async {
    if (_isProcessing) return;

    final originalUser = ref.read(caregiverSessionProvider);

    if (originalUser == null || originalUser.role != UserRole.patient) {
      return;
    }

    setState(() => _isProcessing = true);

    try {
      final title = switch (action) {
        'approve' => 'Approve request?',
        'reject' => 'Reject request?',
        _ => 'Remove Caregiver?',
      };

      final message = switch (action) {
        'approve' =>
          'This Caregiver will be allowed to view '
              'your medication information.',
        'reject' =>
          'This request will be rejected and cannot '
              'currently be reopened.',
        _ =>
          'This Caregiver will lose access to your '
              'medication information. This connection '
              'cannot currently be reopened.',
      };

      final confirmed = await showDialog<bool>(
        context: context,

        builder: (dialogContext) => AlertDialog(
          title: Text(title),
          content: Text(message),

          actions: [
            TextButton(
              onPressed: () => Navigator.of(dialogContext).pop(false),
              child: const Text('Cancel'),
            ),

            TextButton(
              onPressed: () => Navigator.of(dialogContext).pop(true),
              child: const Text('Confirm'),
            ),
          ],
        ),
      );

      if (!mounted || confirmed != true) return;

      final currentUser = ref.read(caregiverSessionProvider);

      if (currentUser == null ||
          currentUser.id != originalUser.id ||
          currentUser.role != UserRole.patient) {
        return;
      }

      final controller = ref.read(caregiverActionsProvider);

      String successMessage;

      switch (action) {
        case 'approve':
          await controller.approveRequest(link.id);
          successMessage = 'Request approved successfully.';
          break;

        case 'reject':
          await controller.rejectRequest(link.id);
          successMessage = 'Request rejected successfully.';
          break;

        default:
          await controller.revokeLink(link.id);
          successMessage = 'Caregiver access removed.';
      }

      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(successMessage)));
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
                    Icons.volunteer_activism_outlined,
                    color: scheme.onPrimaryContainer,
                  ),
                ),

                const SizedBox(width: AppSpacing.md),

                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,

                    children: [
                      Text(
                        link.caregiverName ?? 'Caregiver',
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

            if (link.isPending) ...[
              const SizedBox(height: AppSpacing.md),

              const Text(
                'This Caregiver is requesting access '
                'to your medication information.',
              ),

              const SizedBox(height: AppSpacing.md),

              AppButton(
                label: 'Approve Request',
                icon: Icons.check_circle_outline,

                onPressed: _isProcessing
                    ? null
                    : () => _performAction(link, 'approve'),
              ),

              const SizedBox(height: AppSpacing.sm),

              AppButton(
                label: 'Reject Request',
                icon: Icons.cancel_outlined,
                variant: AppButtonVariant.secondary,

                onPressed: _isProcessing
                    ? null
                    : () => _performAction(link, 'reject'),
              ),
            ],

            if (link.isActive) ...[
              const SizedBox(height: AppSpacing.md),

              const Text(
                'This Caregiver has permission to view '
                'your medication information.',
              ),

              const SizedBox(height: AppSpacing.md),

              AppButton(
                label: 'Remove Access',
                icon: Icons.link_off,
                variant: AppButtonVariant.secondary,

                onPressed: _isProcessing
                    ? null
                    : () => _performAction(link, 'revoke'),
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
    required bool Function(CaregiverLink) filter,
  }) {
    if (state.isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (state.hasError) {
      return AppCard(
        child: Column(
          children: [
            const Text('Unable to load Caregiver information.'),

            const SizedBox(height: AppSpacing.md),

            AppButton(label: 'Retry', onPressed: _refresh),
          ],
        ),
      );
    }

    final links = (state.value ?? []).where(filter).toList();

    if (links.isEmpty) {
      return AppCard(child: Center(child: Text(emptyMessage)));
    }

    return Column(children: links.map(_linkCard).toList());
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(caregiverSessionProvider);

    if (user == null || user.role != UserRole.patient) {
      return const Scaffold(
        body: Center(child: Text('Patient access required.')),
      );
    }

    final receivedRequests = ref.watch(receivedRequestsProvider);

    final linkedCaregivers = ref.watch(linkedCaregiversProvider);

    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return AppScaffold(
      title: 'My Caregivers',
      subtitle: 'Manage access to your medication information',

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
          AppCard(
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,

              children: [
                Icon(
                  Icons.privacy_tip_outlined,
                  color: scheme.primary,
                  size: 30,
                ),

                const SizedBox(width: AppSpacing.md),

                const Expanded(
                  child: Text(
                    'You control who can access your '
                    'medication information. Only approved '
                    'Caregivers can view your records.',
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: AppSpacing.xl),

          Text('Pending Requests', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          _buildList(
            receivedRequests,
            emptyMessage: 'No pending Caregiver requests.',
            filter: (link) => link.isPending,
          ),

          const SizedBox(height: AppSpacing.xl),

          Text('Linked Caregivers', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          _buildList(
            linkedCaregivers,
            emptyMessage: 'No approved Caregivers yet.',
            filter: (link) => link.isActive,
          ),

          const SizedBox(height: AppSpacing.xl),

          Text('Request History', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          _buildList(
            receivedRequests,
            emptyMessage: 'No rejected or revoked requests.',
            filter: (link) =>
                link.status == LinkStatus.rejected ||
                link.status == LinkStatus.revoked,
          ),

          const SizedBox(height: AppSpacing.xl),

          AppButton(
            label: 'Back to Profile',
            variant: AppButtonVariant.secondary,
            onPressed: () => Navigator.of(context).pop(),
          ),
        ],
      ),
    );
  }
}
