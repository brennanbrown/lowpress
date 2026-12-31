class Lowpress < Formula
  include Language::Python::Virtualenv

  desc "One markdown folder, two protocols: static site generator for web and gemini"
  homepage "https://github.com/brennanbrown/lowpress"
  url "https://files.pythonhosted.org/packages/96/a9/449879b11936731a87de38a2626d5c70cbb8ee2bcf160f5e471c0cc283ee/lowpress-0.1.0.tar.gz"
  sha256 "cab05d7622e658f4e7e7abf4747a48dd5911dcc23e31bb13378e560f9c51c2e6"
  license "AGPL-3.0-or-later"

  depends_on "lowdown"
  depends_on "python@3.13"

  resource "pyyaml" do
    url "https://files.pythonhosted.org/packages/e8/84/61687654a726c5a28b92f74c70745ee9bf769167e0222135399fe183abbe/pyyaml-6.0.5.tar.gz"
    sha256 "0a4ff1cc504d5eb9d6b29df2b701379809d9a98a6d30c09a0ae135feb9b3b5f4"
  end

  def install
    virtualenv_install_with_resources
  end

  test do
    system bin/"lowpress", "new", "t", "-y"
    cd "t" do
      system bin/"lowpress"
    end
    assert_predicate testpath/"t/out/www/index.html", :exist?
    assert_predicate testpath/"t/out/gemini/index.gmi", :exist?
  end
end
