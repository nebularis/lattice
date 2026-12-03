// SPDX-License-Identifier: MPL-2.0
using System.Text;
using Lattice.SparqlTestkit;

// The protocol owns standard output, so a library that prints cannot corrupt an answer.
var protocol = new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false)) { NewLine = "\n", AutoFlush = false };
Console.SetOut(Console.Error);

if (args.Length != 1 || args[0] != "serve")
{
    Console.Error.WriteLine("usage: SparqlTestkit serve");
    return 2;
}

var input = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
// A deep query or update recurses deeply in the engine, and a stack overflow cannot be caught, so the server runs on a large stack.
var server = new Thread(() => new Kit().Serve(input, protocol), 1024 * 1024 * 1024);
server.Start();
server.Join();
return 0;
