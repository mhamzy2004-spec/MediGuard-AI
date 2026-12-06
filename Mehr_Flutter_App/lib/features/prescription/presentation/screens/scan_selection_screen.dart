import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

class ScanSelectionScreen extends StatelessWidget {
  const ScanSelectionScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'AI Scanner',
      subtitle: 'Choose what you want to scan',
      maxWidth: 800,
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _ScanOption(
            icon: Icons.document_scanner_outlined,
            title: 'Scan Prescription',
            description: 'Extract medicine names, strengths, doses and instructions from a prescription.',
            onTap: () => context.go(Routes.scanPrescription),
          ),
          const SizedBox(height: 20),
          _ScanOption(
            icon: Icons.medication_outlined,
            title: 'Scan Medicine',
            description: 'Identify medicine packaging using AI and OCR.',
            onTap: () => context.go(Routes.scanMedicine),
          ),
          const SizedBox(height: 20),
          const Text(
            'AI results require review and do not replace professional medical advice.',
          ),
        ],
      ),
    );
  }
}

class _ScanOption extends StatelessWidget {
  const _ScanOption({
    required this.icon,
    required this.title,
    required this.description,
    required this.onTap,
  });

  final IconData icon;
  final String title;
  final String description;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Row(
            children: [
              Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  color: theme.colorScheme.primaryContainer,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Icon(
                  icon,
                  size: 32,
                  color: theme.colorScheme.onPrimaryContainer,
                ),
              ),
              const SizedBox(width: 20),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title, style: theme.textTheme.titleLarge),
                    const SizedBox(height: 8),
                    Text(description),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right),
            ],
          ),
        ),
      ),
    );
  }
}
