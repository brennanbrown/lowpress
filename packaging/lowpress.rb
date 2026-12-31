class Lowpress < Formula
  include Language::Python::Virtualenv

  desc "One markdown folder, two protocols: static site generator for web and gemini"
  homepage "https://github.com/brennanbrown/lowpress"
  url "https://files.pythonhosted.org/packages/07/52/8c208bd4b4568dc8f7823cf3c327555d309eb2afa8bd1313ec0522b0d375/lowpress-0.2.1.tar.gz"
  sha256 "de39018eb39d862bafdeb9b62a441c3f226ef29a9963d9ae6677fbf2fbd97134"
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
