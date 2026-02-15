package com.codex.tryandroid

import android.widget.Toast
import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.recyclerview.widget.RecyclerView
import com.codex.tryandroid.databinding.ItemSentenceBinding

class SentenceAdapter : RecyclerView.Adapter<SentenceAdapter.ViewHolder>() {
    private val items = ArrayList<SentenceResult>()

    fun submitList(newItems: List<SentenceResult>) {
        items.clear()
        items.addAll(newItems)
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val inflater = LayoutInflater.from(parent.context)
        return ViewHolder(ItemSentenceBinding.inflate(inflater, parent, false))
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        holder.bind(items[position])
    }

    override fun getItemCount(): Int = items.size

    class ViewHolder(
        private val binding: ItemSentenceBinding,
    ) : RecyclerView.ViewHolder(binding.root) {
        fun bind(item: SentenceResult) {
            binding.source.text = "${item.index}. ${item.source}"
            binding.ipa.text = item.ipa

            binding.source.setOnLongClickListener {
                Clipboard.writeText(it.context, "Source", item.source)
                Toast.makeText(it.context, "已复制原文", Toast.LENGTH_SHORT).show()
                true
            }
            binding.ipa.setOnLongClickListener {
                Clipboard.writeText(it.context, "IPA", item.ipa)
                Toast.makeText(it.context, "已复制 IPA", Toast.LENGTH_SHORT).show()
                true
            }
        }
    }
}

