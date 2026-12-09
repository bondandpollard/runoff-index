// create_index.cpp
// Bond and Pollard Ltd
// 09/12/2026  0.01  IAB  Initial standalone index consolidation engine.
// 09/12/2026  0.02  IAB  Optional output filename with overwrite protection.
// 09/12/2026  0.03  IAB  Optional single- and two-column formatting.

#include <algorithm>
#include <charconv>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <system_error>
#include <vector>

// Sort alphabetically without merging differently spelt/cased terms.
std::string upper_ascii(std::string value)
{
    for (char& c : value)
        if (c >= 'a' && c <= 'z')
            c = static_cast<char>(c - 'a' + 'A');
    return value;
}

struct TermOrder
{
    bool operator()(const std::string& a, const std::string& b) const
    {
        const std::string upper_a = upper_ascii(a);
        const std::string upper_b = upper_ascii(b);
        if (upper_a != upper_b)
            return upper_a < upper_b;
        return a < b;
    }
};

using Index = std::map<std::string, std::set<int>, TermOrder>;

// Read one term followed by a positive decimal page number.
void read_record(const std::string& line, Index& index)
{
    const std::size_t end = line.find_last_not_of(" \t\r");
    if (end == std::string::npos)
        throw std::runtime_error("empty record");

    const std::size_t separator = line.find_last_of(" \t", end);
    if (separator == std::string::npos)
        throw std::runtime_error("expected a term and a page number");

    const std::size_t term_start = line.find_first_not_of(" \t");
    const std::size_t term_end = line.find_last_not_of(" \t", separator);
    if (term_end == std::string::npos || term_end < term_start)
        throw std::runtime_error("missing index term");

    const std::string term = line.substr(term_start, term_end - term_start + 1);
    for (unsigned char c : term)
        if (c < 32 || c == 127)
            throw std::runtime_error("control character in index term");

    const char* first = line.data() + separator + 1;
    const char* last = line.data() + end + 1;
    int page = 0;
    const auto result = std::from_chars(first, last, page);
    if (result.ec != std::errc() || result.ptr != last || page <= 0)
        throw std::runtime_error("invalid positive integer page number");

    // The set stores distinct page numbers in numerical order.
    index[term].insert(page);
}

Index read_index(std::istream& input)
{
    Index index;
    std::string line;
    std::size_t line_number = 0;
    while (std::getline(input, line))
    {
        ++line_number;
        try
        {
            read_record(line, index);
        }
        catch (const std::runtime_error& error)
        {
            throw std::runtime_error("line " + std::to_string(line_number) +
                                     ": " + error.what());
        }
    }
    if (input.bad() || !input.eof())
        throw std::runtime_error("error reading input file");
    return index;
}

// Write a single page, two individual pages, or an inclusive range.
void write_sequence(std::ostream& output, int first, int last)
{
    output << first;
    if (last - first == 1)
        output << ", " << last;
    else if (last - first >= 2)
        output << " - " << last;
}

void write_references(std::ostream& output, const std::set<int>& pages)
{
    if (pages.empty())
        return;

    auto page = pages.begin();
    int first = *page;
    int last = *page;
    for (++page; page != pages.end(); ++page)
    {
        if (*page - last == 1)
            last = *page;
        else
        {
            write_sequence(output, first, last);
            output << ", ";
            first = last = *page;
        }
    }
    write_sequence(output, first, last);
}

void write_index(std::ostream& output, const Index& index)
{
    for (const auto& entry : index)
    {
        output << entry.first << ' ';
        write_references(output, entry.second);
        output << '\n';
    }
    if (!output)
        throw std::runtime_error("error writing output");
}

// Plain output is retained unless a formatted column count is requested.
struct Layout
{
    int columns = 0;
    int width = 40;
    int gap = 4;
    int indent = 4;
};

// Approximate display width by UTF-8 code points, not bytes.
// Wide characters and combining marks may occupy a different visual width.
std::size_t text_width(const std::string& text)
{
    std::size_t width = 0;
    for (unsigned char c : text)
        if ((c & 0xc0) != 0x80)
            ++width;
    return width;
}

// Return the byte offset after at most count UTF-8 code points.
std::size_t column_end(const std::string& text, std::size_t start,
                       std::size_t count)
{
    std::size_t pos = start;
    while (pos < text.size() && count > 0)
    {
        ++pos;
        while (pos < text.size() &&
               (static_cast<unsigned char>(text[pos]) & 0xc0) == 0x80)
            ++pos;
        --count;
    }
    return pos;
}

// Wrap a complete entry at spaces where possible. Split an overlong word
// at character boundaries rather than truncating it or crossing columns.
std::vector<std::string> wrap_entry(const std::string& text, const Layout& layout)
{
    std::vector<std::string> lines;
    std::size_t start = 0;
    while (start < text.size())
    {
        const int indent = lines.empty() ? 0 : layout.indent;
        std::size_t end = column_end(text, start, layout.width - indent);
        if (end < text.size())
        {
            const std::size_t space = text.rfind(' ', end);
            if (space != std::string::npos && space > start)
                end = space;
        }
        std::size_t trimmed_end = end;
        while (trimmed_end > start && text[trimmed_end - 1] == ' ')
            --trimmed_end;
        lines.push_back(std::string(indent, ' ') +
                        text.substr(start, trimmed_end - start));
        start = end;
        while (start < text.size() && text[start] == ' ')
            ++start;
    }
    return lines;
}

void write_formatted_index(std::ostream& output, const Index& index,
                           const Layout& layout)
{
    std::vector<std::string> lines;
    std::vector<std::size_t> entry_ends;
    for (const auto& entry : index)
    {
        std::ostringstream text;
        text << entry.first << ' ';
        write_references(text, entry.second);
        const auto wrapped = wrap_entry(text.str(), layout);
        lines.insert(lines.end(), wrapped.begin(), wrapped.end());
        entry_ends.push_back(lines.size());
    }

    // Choose the entry boundary nearest half the total number of lines.
    // Entries never straddle columns; the left column wins a balance tie.
    std::size_t split = lines.size();
    if (layout.columns == 2 && entry_ends.size() > 1)
    {
        std::size_t best_difference = lines.size();
        for (std::size_t end : entry_ends)
        {
            if (end == lines.size())
                break;
            const std::size_t right = lines.size() - end;
            const std::size_t difference = end > right ? end - right : right - end;
            if (difference <= best_difference)
            {
                best_difference = difference;
                split = end;
            }
        }
    }

    // Read down the left column first, then down the right column.
    const std::size_t right_count = lines.size() - split;
    for (std::size_t row = 0; row < std::max(split, right_count); ++row)
    {
        if (row < split)
            output << lines[row];
        if (row < right_count)
        {
            const std::size_t left_width = row < split ? text_width(lines[row]) : 0;
            output << std::string(layout.width + layout.gap - left_width, ' ')
                   << lines[split + row];
        }
        output << '\n';
    }
    if (!output)
        throw std::runtime_error("error writing output");
}

void write_output(std::ostream& output, const Index& index, const Layout& layout)
{
    if (layout.columns == 0)
        write_index(output, index);
    else
        write_formatted_index(output, index, layout);
}

struct Options
{
    std::string input_filename;
    std::string output_filename;
    Layout layout;
};

int option_number(const std::string& option, const std::string& value,
                  int minimum, int maximum)
{
    int number = 0;
    const auto result = std::from_chars(value.data(), value.data() + value.size(), number);
    if (result.ec != std::errc() || result.ptr != value.data() + value.size() ||
        number < minimum || number > maximum)
        throw std::invalid_argument(option + " must be an integer from " +
                                    std::to_string(minimum) + " to " +
                                    std::to_string(maximum));
    return number;
}

Options parse_options(int argc, char* argv[])
{
    if (argc < 2 || std::string(argv[1]).empty())
        throw std::invalid_argument("missing input filename");
    Options options;
    options.input_filename = argv[1];
    std::set<std::string> seen;
    for (int i = 2; i < argc; ++i)
    {
        const std::string arg = argv[i];
        if (arg.rfind("--", 0) != 0)
        {
            if (arg.empty() || !options.output_filename.empty())
                throw std::invalid_argument("unexpected output filename: " + arg);
            options.output_filename = arg;
            continue;
        }
        if (arg != "--columns" && arg != "--width" &&
            arg != "--gap" && arg != "--indent")
            throw std::invalid_argument("unknown option: " + arg);
        if (!seen.insert(arg).second)
            throw std::invalid_argument("duplicate option: " + arg);
        if (++i == argc)
            throw std::invalid_argument("missing value for " + arg);
        if (arg == "--columns")
            options.layout.columns = option_number(arg, argv[i], 1, 2);
        else if (arg == "--width")
            options.layout.width = option_number(arg, argv[i], 8, 1000);
        else if (arg == "--gap")
            options.layout.gap = option_number(arg, argv[i], 1, 1000);
        else
            options.layout.indent = option_number(arg, argv[i], 0, 999);
    }
    if (!seen.empty() && options.layout.columns == 0)
        throw std::invalid_argument("layout options require --columns 1 or 2");
    if (options.layout.indent >= options.layout.width)
        throw std::invalid_argument("indent must be less than column width");
    return options;
}

// Refuse an existing destination, including directories and symbolic links.
// This check assumes no other process creates the path before it is opened.
void write_index_file(const std::string& filename, const Index& index,
                      const Layout& layout)
{
    std::error_code error;
    const auto status = std::filesystem::symlink_status(filename, error);
    if (error && error != std::errc::no_such_file_or_directory)
        throw std::runtime_error("cannot inspect output file: " + filename +
                                 ": " + error.message());
    if (status.type() != std::filesystem::file_type::not_found)
        throw std::runtime_error("output destination already exists: " + filename);

    std::ofstream output(filename);
    if (!output)
        throw std::runtime_error("cannot open output file: " + filename);

    write_output(output, index, layout);
    output.close();
    if (!output)
        throw std::runtime_error("error closing output file: " + filename);
}

int main(int argc, char* argv[])
{
    Options options;
    try
    {
        options = parse_options(argc, argv);
    }
    catch (const std::invalid_argument& error)
    {
        std::cerr << "Error: " << error.what() << '\n'
                  << "Usage: create_index <input-file> [output-file]"
                  << " [--columns 1|2] [--width N] [--gap N] [--indent N]\n";
        return 2;
    }
    try
    {
        std::ifstream input(options.input_filename);
        if (!input)
            throw std::runtime_error("cannot open input file: " + options.input_filename);

        // Validate all records before producing any index entries.
        const Index index = read_index(input);
        if (!options.output_filename.empty())
            write_index_file(options.output_filename, index, options.layout);
        else
        {
            write_output(std::cout, index, options.layout);
            std::cout.flush();
            if (!std::cout)
                throw std::runtime_error("error writing output");
        }
    }
    catch (const std::exception& error)
    {
        std::cerr << "Error: " << error.what() << '\n';
        return 1;
    }
    return 0;
}
