package com.codex.tryandroid

import android.os.Bundle
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import com.codex.tryandroid.databinding.ActivityMainBinding
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private val executor = Executors.newSingleThreadExecutor()
    private val adapter = SentenceAdapter()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        setSupportActionBar(binding.toolbar)

        binding.results.layoutManager = LinearLayoutManager(this)
        binding.results.adapter = adapter

        binding.pasteButton.setOnClickListener { pasteAndConvert() }
        binding.convertButton.setOnClickListener { convert(binding.input.text?.toString().orEmpty()) }
        binding.clearButton.setOnClickListener {
            binding.input.setText("")
            adapter.submitList(emptyList())
        }
    }

    override fun onDestroy() {
        executor.shutdown()
        super.onDestroy()
    }

    private fun pasteAndConvert() {
        val text = Clipboard.readText(this)
        if (text.isNullOrBlank()) {
            Toast.makeText(this, R.string.clipboard_empty, Toast.LENGTH_SHORT).show()
            return
        }
        binding.input.setText(text)
        convert(text)
    }

    private fun convert(text: String) {
        val sentences = splitToSentences(text)
        if (sentences.isEmpty()) {
            adapter.submitList(emptyList())
            return
        }

        setLoading(true)
        executor.execute {
            val (results, error) = try {
                ensurePythonStarted()

                val inputJson = JSONArray(sentences).toString()
                val py = Python.getInstance()
                val bridge = py.getModule("ipa_bridge")
                val output = bridge.callAttr("phonemize_sentences", inputJson).toString()

                if (output.trimStart().startsWith("{")) {
                    val obj = JSONObject(output)
                    emptyList<SentenceResult>() to (obj.optString("error").ifBlank { null })
                } else {
                    parseResults(output) to null
                }
            } catch (e: Exception) {
                emptyList<SentenceResult>() to (e.message ?: e.javaClass.simpleName)
            }

            runOnUiThread {
                setLoading(false)
                if (!error.isNullOrBlank()) {
                    Toast.makeText(this, getString(R.string.convert_failed) + ": " + error, Toast.LENGTH_LONG).show()
                }
                adapter.submitList(results)
            }
        }
    }

    private fun ensurePythonStarted() {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(this))
        }
    }

    private fun setLoading(loading: Boolean) {
        binding.progress.visibility = if (loading) View.VISIBLE else View.GONE
        binding.pasteButton.isEnabled = !loading
        binding.convertButton.isEnabled = !loading
        binding.clearButton.isEnabled = !loading
    }

    private fun parseResults(outputJson: String): List<SentenceResult> {
        val array = JSONArray(outputJson)
        val results = ArrayList<SentenceResult>(array.length())
        for (i in 0 until array.length()) {
            val obj = array.getJSONObject(i)
            val source = obj.optString("source")
            val ipa = obj.optString("ipa")
            results.add(SentenceResult(index = i + 1, source = source, ipa = ipa))
        }
        return results
    }

    private fun splitToSentences(text: String): List<String> {
        val normalized = text.replace("\r\n", "\n").replace('\r', '\n')
        val lines = normalized.split('\n')
        val results = ArrayList<String>()
        val sentenceBoundary = Regex("(?<=[。！？!?；;])")

        for (line in lines) {
            val trimmedLine = line.trim()
            if (trimmedLine.isEmpty()) continue

            val parts = trimmedLine.split(sentenceBoundary)
            for (p in parts) {
                val t = p.trim()
                if (t.isNotEmpty()) {
                    results.add(t)
                }
            }
        }
        return results
    }
}
