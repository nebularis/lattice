// SPDX-License-Identifier: MPL-2.0
using System.Text;
using System.Text.Json;
using VDS.RDF;
using VDS.RDF.Parsing;
using VDS.RDF.Parsing.Handlers;
using VDS.RDF.Query;
using VDS.RDF.Query.Datasets;
using VDS.RDF.Update;
using VDS.RDF.Writing;

namespace Lattice.SparqlTestkit;

/// <summary>
/// Test-only dotNetRDF, for tests that run SPARQL on a fourth engine (ADR-A157, with ADR-A125 and ADR-A83's pattern).
/// <c>serve</c> holds in-memory datasets and answers one JSON request per line on standard input with one JSON line on
/// standard output, the protocol of <c>platform/sparql-testkit</c> request for request. A request that fails answers
/// <c>{"error": "..."}</c> and does not end the server, which ends when standard input does.
/// The engine is Leviathan over dotNetRDF's in-memory triple store. A load parses its whole text before it changes
/// anything, and an update runs on a copy of the dataset that replaces it only if every operation succeeded, so a request
/// that fails leaves the dataset as it was. The default graph is the dataset's own default graph, never the union.
/// </summary>
internal sealed class Kit
{
    private readonly Dictionary<string, TripleStore> stores = new();

    private TripleStore Store(string name)
    {
        if (!stores.TryGetValue(name, out var store))
        {
            store = Fresh();
            stores[name] = store;
        }
        return store;
    }

    /// <summary>An empty store holding the default graph, which is the graph with no name.</summary>
    private static TripleStore Fresh()
    {
        var store = new TripleStore();
        store.Add(new Graph());
        return store;
    }

    /// <summary>The store as it is now, graph by graph, so that an update can run on the copy.</summary>
    private static TripleStore Copy(TripleStore source)
    {
        var copy = new TripleStore();
        foreach (var graph in source.Graphs)
        {
            var clone = new Graph(graph.Name);
            clone.Assert(graph.Triples);
            copy.Add(clone);
        }
        return copy;
    }

    /// <summary>Quads read from N-Quads or TriG text, kept until the whole text has parsed.</summary>
    private sealed class Quads : BaseRdfHandler
    {
        public readonly List<(Triple Triple, IRefNode? Graph)> Items = new();
        public override bool AcceptsAll => true;
        protected override bool HandleTripleInternal(Triple t) { Items.Add((t, null)); return true; }
        protected override bool HandleQuadInternal(Triple t, IRefNode graph) { Items.Add((t, graph)); return true; }
    }

    public void Load(string name, string format, string data)
    {
        var store = Store(name);
        var quads = new Quads();
        switch (format)
        {
            case "nquads": new NQuadsParser(NQuadsSyntax.Rdf11).Load(quads, new StringReader(data)); break;
            case "trig": new TriGParser(TriGSyntax.Rdf11).Load(quads, new StringReader(data)); break;
            default: throw new ArgumentException($"unknown format {format}, expected nquads or trig");
        }
        // Parsing has succeeded, so what follows cannot fail part way. A blank node keeps its label, which makes it the same node in every load.
        foreach (var (triple, graphName) in quads.Items)
        {
            if (!store.HasGraph(graphName))
            {
                store.Add(new Graph(graphName));
            }
            store[graphName].Assert(triple);
        }
    }

    public void Update(string name, string text)
    {
        var commands = new SparqlUpdateParser().ParseFromString(text);
        var copy = Copy(Store(name));
        var processor = new LeviathanUpdateProcessor(new InMemoryDataset(copy, (IRefNode?)null, false), _ => { });
        processor.ProcessCommandSet(commands);
        processor.Flush();
        stores[name] = copy;
    }

    public void Reset(string name) => stores[name] = Fresh();

    /// <summary>The form of the answer and the JSON text of its result.</summary>
    public (string Form, string Json) Query(string name, string text)
    {
        var query = new SparqlQueryParser(SparqlQuerySyntax.Sparql_1_1).ParseFromString(text);
        var processor = new LeviathanQueryProcessor(new InMemoryDataset(Store(name), (IRefNode?)null, false), _ => { });
        var result = processor.ProcessQuery(query);
        switch (result)
        {
            case SparqlResultSet set:
                return set.ResultsType == SparqlResultsType.Boolean
                    ? ("ask", "{\"head\":{},\"boolean\":" + (set.Result ? "true" : "false") + "}")
                    : ("select", SelectJson(query, set));
            case IGraph graph:
                return ("graph", JsonString(NTriples(graph)));
            default:
                throw new InvalidOperationException($"the engine returned a {result?.GetType().Name ?? "null"}, which is neither a result set nor a graph");
        }
    }

    /// <summary>
    /// The SPARQL 1.1 JSON results of a SELECT, with <c>head.vars</c> in the order the query names its variables, which the
    /// result set of dotNetRDF does not keep. A variable a solution does not bind is left out of that solution.
    /// </summary>
    private static string SelectJson(SparqlQuery query, SparqlResultSet set)
    {
        var names = query.Variables.Where(v => v.IsResultVariable).Select(v => v.Name).ToList();
        using var stream = new MemoryStream();
        using (var json = new Utf8JsonWriter(stream))
        {
            json.WriteStartObject();
            json.WriteStartObject("head");
            json.WriteStartArray("vars");
            foreach (var name in names) json.WriteStringValue(name);
            json.WriteEndArray();
            json.WriteEndObject();
            json.WriteStartObject("results");
            json.WriteStartArray("bindings");
            foreach (var solution in set.Results)
            {
                json.WriteStartObject();
                foreach (var name in names)
                {
                    if (!solution.HasBoundValue(name)) continue;
                    json.WriteStartObject(name);
                    WriteTerm(json, solution[name]);
                    json.WriteEndObject();
                }
                json.WriteEndObject();
            }
            json.WriteEndArray();
            json.WriteEndObject();
            json.WriteEndObject();
        }
        return Encoding.UTF8.GetString(stream.ToArray());
    }

    private static void WriteTerm(Utf8JsonWriter json, INode node)
    {
        switch (node)
        {
            case IUriNode uri:
                json.WriteString("type", "uri");
                json.WriteString("value", uri.Uri.OriginalString);
                break;
            case IBlankNode blank:
                json.WriteString("type", "bnode");
                json.WriteString("value", blank.InternalID);
                break;
            case ILiteralNode literal:
                json.WriteString("type", "literal");
                json.WriteString("value", literal.Value);
                if (!string.IsNullOrEmpty(literal.Language))
                {
                    json.WriteString("xml:lang", literal.Language);
                }
                else if (literal.DataType != null && literal.DataType.AbsoluteUri != XsdString)
                {
                    json.WriteString("datatype", literal.DataType.AbsoluteUri);
                }
                break;
            default:
                throw new NotSupportedException($"a {node.NodeType} cannot be written as a SPARQL JSON term");
        }
    }

    private const string XsdString = "http://www.w3.org/2001/XMLSchema#string";

    /// <summary>
    /// The triples of a graph as N-Triples text, one per line. The writer of dotNetRDF writes a plain literal as an
    /// <c>xsd:string</c> literal, which is the same RDF 1.1 term but not the text the other kits give, so the kit writes the lines itself.
    /// </summary>
    private static string NTriples(IGraph graph)
    {
        var text = new StringBuilder();
        foreach (var triple in graph.Triples)
        {
            text.Append(NTriplesTerm(triple.Subject)).Append(' ').Append(NTriplesTerm(triple.Predicate)).Append(' ').Append(NTriplesTerm(triple.Object)).Append(" .\n");
        }
        return text.ToString();
    }

    private static string NTriplesTerm(INode node)
    {
        switch (node)
        {
            case IUriNode uri:
                return "<" + uri.Uri.OriginalString + ">";
            case IBlankNode blank:
                return "_:" + BlankLabel(blank.InternalID);
            case ILiteralNode literal:
                var quoted = new StringBuilder("\"");
                foreach (var c in literal.Value)
                {
                    switch (c)
                    {
                        case '"': quoted.Append("\\\""); break;
                        case '\\': quoted.Append("\\\\"); break;
                        case '\n': quoted.Append("\\n"); break;
                        case '\r': quoted.Append("\\r"); break;
                        case '\t': quoted.Append("\\t"); break;
                        default:
                            if (c < 0x20) quoted.Append("\\u").Append(((int)c).ToString("x4")); else quoted.Append(c);
                            break;
                    }
                }
                quoted.Append('"');
                if (!string.IsNullOrEmpty(literal.Language)) quoted.Append('@').Append(literal.Language);
                else if (literal.DataType != null && literal.DataType.AbsoluteUri != XsdString) quoted.Append("^^<").Append(literal.DataType.OriginalString).Append('>');
                return quoted.ToString();
            default:
                throw new NotSupportedException($"a {node.NodeType} cannot be written as an N-Triples term");
        }
    }

    /// <summary>A blank node label N-Triples can carry, the label itself where it is one, and its hexadecimal form where it is not.</summary>
    private static string BlankLabel(string id) =>
        id.Length > 0 && id.All(c => char.IsAsciiLetterOrDigit(c) || c == '_') ? id : "x" + Convert.ToHexString(Encoding.UTF8.GetBytes(id));

    internal static string JsonString(string text) => JsonSerializer.Serialize(text, JsonOptions);

    private static readonly JsonSerializerOptions JsonOptions = new() { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

    /// <summary>The one-line answer to one request line.</summary>
    public string Answer(string line)
    {
        try
        {
            using var request = JsonDocument.Parse(line);
            var root = request.RootElement;
            if (root.ValueKind != JsonValueKind.Object || !root.TryGetProperty("op", out var opElement))
            {
                throw new ArgumentException("a request needs an op");
            }
            var op = opElement.GetString();
            var name = root.TryGetProperty("dataset", out var dataset) ? dataset.GetString()! : "default";
            string Field(string key) => root.TryGetProperty(key, out var value) && value.ValueKind == JsonValueKind.String
                ? value.GetString()!
                : throw new ArgumentException($"a {op} request needs {key}");
            switch (op)
            {
                case "load":
                    Load(name, Field("format"), Field("data"));
                    return "{\"result\": \"ok\"}";
                case "update":
                    Update(name, Field("text"));
                    return "{\"result\": \"ok\"}";
                case "reset":
                    Reset(name);
                    return "{\"result\": \"ok\"}";
                case "query":
                    var (form, json) = Query(name, Field("text"));
                    return "{\"form\": \"" + form + "\", \"result\": " + json + "}";
                case "drop":
                    stores.Remove(name);
                    return "{\"result\": \"ok\"}";
                default:
                    throw new ArgumentException($"unknown op {op}");
            }
        }
        catch (Exception failure)
        {
            return "{\"error\": " + JsonString(failure.GetType().Name + ": " + failure.Message) + "}";
        }
    }

    /// <summary>Answers each line of <paramref name="input"/> on <paramref name="output"/> until it ends.</summary>
    public void Serve(TextReader input, TextWriter output)
    {
        string? line;
        while ((line = input.ReadLine()) != null)
        {
            if (string.IsNullOrWhiteSpace(line))
            {
                continue;
            }
            // One line is one answer, in every host's reading, never a platform separator.
            output.Write(Answer(line));
            output.Write('\n');
            output.Flush();
        }
    }
}
