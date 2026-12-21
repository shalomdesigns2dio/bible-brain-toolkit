<?php

namespace Drupal\bible_brain;

/**
 * Adapter that lets the Bible Brain core use Drupal's cache backend.
 */
class DrupalCache {

  /** Read a value from Drupal's cache. */
  public function get($key) {
    $item = \Drupal::cache()->get('bible_brain:' . $key);
    return $item ? $item->data : NULL;
  }

  /** Write a value to Drupal's cache with a lifetime in seconds. */
  public function set($key, $value, $ttl) {
    \Drupal::cache()->set('bible_brain:' . $key, $value, time() + (int) $ttl, ['bible_brain']);
  }

}
