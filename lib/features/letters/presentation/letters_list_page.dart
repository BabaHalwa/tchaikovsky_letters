import 'package:flutter/material.dart';

import '../../../core/utils/debouncer.dart';
import '../data/letter_repository.dart';
import '../domain/letter_summary.dart';
import 'letter_detail_page.dart';
import 'widgets/letter_list_tile.dart';

class LettersListPage extends StatefulWidget {
  const LettersListPage({super.key, required this.repository});

  final LetterRepository repository;

  @override
  State<LettersListPage> createState() => _LettersListPageState();
}

class _LettersListPageState extends State<LettersListPage> {
  final TextEditingController _searchController = TextEditingController();
  final Debouncer _debouncer = Debouncer(delay: const Duration(milliseconds: 350));

  List<LetterSummary> _letters = const [];
  bool _isLoading = true;
  bool _isDescending = false;
  String _query = '';
  Object? _error;

  @override
  void initState() {
    super.initState();
    _searchController.addListener(() {
      if (mounted) {
        setState(() {});
      }
    });
    _loadLetters();
  }

  @override
  void dispose() {
    _searchController.dispose();
    _debouncer.dispose();
    super.dispose();
  }

  Future<void> _loadLetters() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final letters = await widget.repository.fetchLetters(
        query: _query,
        sort: _isDescending ? 'desc' : 'asc',
      );
      if (!mounted) {
        return;
      }
      setState(() {
        _letters = letters;
        _isLoading = false;
      });
    } catch (error) {
      if (!mounted) {
        return;
      }
      setState(() {
        _error = error;
        _isLoading = false;
      });
    }
  }

  void _onSearchChanged(String value) {
    _debouncer.run(() {
      if (!mounted) {
        return;
      }
      setState(() {
        _query = value.trim();
      });
      _loadLetters();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Tchaikovsky Letters'),
        actions: [
          IconButton(
            onPressed: () {
              setState(() {
                _isDescending = !_isDescending;
              });
              _loadLetters();
            },
            tooltip: _isDescending ? 'Sort oldest first' : 'Sort newest first',
            icon: Icon(_isDescending ? Icons.south : Icons.north),
          ),
        ],
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: TextField(
              controller: _searchController,
              onChanged: _onSearchChanged,
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search),
                hintText: 'Search title, recipient, or translation text',
                suffixIcon: _searchController.text.isEmpty
                    ? null
                    : IconButton(
                        onPressed: () {
                          _searchController.clear();
                          _onSearchChanged('');
                          setState(() {});
                        },
                        icon: const Icon(Icons.clear),
                      ),
                border: const OutlineInputBorder(),
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Align(
              alignment: Alignment.centerLeft,
              child: Text(
                _isDescending ? 'Sorted: newest first' : 'Sorted: oldest first',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
          ),
          const SizedBox(height: 8),
          Expanded(child: _buildBody()),
        ],
      ),
    );
  }

  Widget _buildBody() {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_error != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            'Could not load letters.\n\n$_error',
            textAlign: TextAlign.center,
          ),
        ),
      );
    }
    if (_letters.isEmpty) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Text(
            'No letters matched this search.',
            textAlign: TextAlign.center,
          ),
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: _loadLetters,
      child: ListView.separated(
        itemCount: _letters.length,
        separatorBuilder: (context, index) => const Divider(height: 1),
        itemBuilder: (context, index) {
          final letter = _letters[index];
          return LetterListTile(
            letter: letter,
            onTap: () {
              Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => LetterDetailPage(
                    letterId: letter.id,
                    repository: widget.repository,
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
