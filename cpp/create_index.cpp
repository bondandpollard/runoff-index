// create_index.cpp
// Bond and Pollard Ltd
// 09/12/2026  0.01  IAB  Initial standalone index consolidation engine.
// 09/12/2026  0.02  IAB  Optional output filename with overwrite protection.

#include <algorithm>
#include <charconv>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <system_error>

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

// Refuse an existing destination, including directories and symbolic links.
// This check assumes no other process creates the path before it is opened.
void write_index_file(const std::string& filename, const Index& index)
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

    write_index(output, index);
    output.close();
    if (!output)
        throw std::runtime_error("error closing output file: " + filename);
}

int main(int argc, char* argv[])
{
    if (argc != 2 && argc != 3)
    {
        std::cerr << "Usage: create_index <input-file> [output-file]\n";
        return 2;
    }
    try
    {
        std::ifstream input(argv[1]);
        if (!input)
            throw std::runtime_error("cannot open input file: " + std::string(argv[1]));

        // Validate all records before producing any index entries.
        const Index index = read_index(input);
        if (argc == 3)
            write_index_file(argv[2], index);
        else
        {
            write_index(std::cout, index);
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
